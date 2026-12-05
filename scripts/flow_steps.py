"""The parts of the workflow script that every task shares (ADR-23, B-72).

A task is a list of ``Step`` values. ``run_steps`` runs them in order and stops at the first
that is not ok, unless that step has ``stop=False``; each step's output is judged by a
function, and ``report`` prints one line per step, in the format of ``run_gates.py``.
A check script: in the devops engineer's lane, watched at G2.
"""

import os
import re
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

TAIL = 30
Judge = Callable[[int, str], "Verdict"]
Runner = Callable[..., "subprocess.CompletedProcess[str]"]  # subprocess.run's signature


@dataclass(frozen=True)
class Verdict:
    """How a step's result reads: ``ok``, a one-line summary, and lines shown under it."""

    ok: bool
    summary: str
    details: tuple[str, ...] = ()


@dataclass(frozen=True)
class Step:
    """One step: the name the report shows, the command it runs, and how its result is judged."""

    name: str
    argv: tuple[str, ...]
    judge: Judge
    env: tuple[tuple[str, str], ...] = ()  # variables added to the caller's environment
    stop: bool = True  # False: when not ok, the step shows FAIL and the next steps still run


@dataclass(frozen=True)
class Result:
    """What one step did: ``status`` is ``ok``, ``FAIL`` or ``skip``."""

    step: Step
    status: str
    seconds: float
    verdict: Verdict


def run_steps(
    steps: Sequence[Step], cwd: Path, logs: Path, runner: Runner = subprocess.run
) -> list[Result]:
    """Run the steps in order; after a step that is not ok and stops, the rest are ``skip``."""
    results: list[Result] = []
    failed = False
    for number, step in enumerate(steps, start=1):
        if failed:
            results.append(Result(step, "skip", 0.0, Verdict(False, "")))
            continue
        start = time.monotonic()
        code, output = _run(step, cwd, runner)
        seconds = time.monotonic() - start
        (logs / f"{number}-{_slug(step.name)}.log").write_text(output, encoding="utf-8")
        verdict = step.judge(code, output)
        failed = not verdict.ok and step.stop
        results.append(Result(step, "ok" if verdict.ok else "FAIL", seconds, verdict))
    return results


def _run(step: Step, cwd: Path, runner: Runner) -> tuple[int, str]:
    """Run one step's command; return its exit status and its output."""
    try:
        done = runner(
            step.argv,
            cwd=cwd,
            env={**os.environ, **dict(step.env)},
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as error:  # the program is missing or cannot be started
        return 127, f"cannot run {step.argv[0]}: {error}\n"
    return done.returncode, done.stdout


def _slug(name: str) -> str:
    return re.sub(r"[^\w.+-]+", "-", name)


def _last_line(output: str) -> str:
    """The last non-empty line, without surrounding spaces and ``=``; empty for no output."""
    lines = [line.strip().strip("=").strip() for line in output.splitlines()]
    lines = [line for line in lines if line]
    return lines[-1] if lines else ""


def exit_zero(code: int, output: str) -> Verdict:
    """ok when the exit status is 0; the summary is the last non-empty line."""
    if code == 0:
        return Verdict(True, _last_line(output))
    return Verdict(False, _last_line(output), tuple(output.splitlines()[-TAIL:]))


def show_all(code: int, output: str) -> Verdict:
    """As ``exit_zero``, and every output line is shown under the step."""
    details = tuple(line.rstrip() for line in output.splitlines())
    return Verdict(code == 0, _last_line(output), details)


def save_to(path: Path) -> Judge:
    """A judge that writes the output to ``path``: ok when the exit status is 0."""

    def judge(code: int, output: str) -> Verdict:
        if code != 0:
            return exit_zero(code, output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(output, encoding="utf-8")
        return Verdict(True, f"saved {len(output.splitlines())} lines to {path}")

    return judge


def same_as(path: Path) -> Judge:
    """A judge that compares the output with ``path``'s text: ok when they are equal."""

    def judge(code: int, output: str) -> Verdict:
        if not path.exists():
            return Verdict(False, f"no baseline: run qa-start first ({path})")
        baseline = path.read_text(encoding="utf-8")
        if output == baseline:
            return Verdict(True, "unchanged since the baseline")
        added = sorted(set(output.splitlines()) - set(baseline.splitlines()))
        removed = sorted(set(baseline.splitlines()) - set(output.splitlines()))
        details = tuple(f"+ {line}" for line in added) + tuple(f"- {line}" for line in removed)
        return Verdict(False, "changed since the baseline", details)

    return judge


def triggers(code: int, output: str) -> Verdict:
    """ok when the exit status is 0; the ``TRIGGER:`` lines are counted and shown."""
    if code != 0:
        return exit_zero(code, output)
    found = tuple(line for line in output.splitlines() if line.startswith("TRIGGER:"))
    if not found:
        return Verdict(True, "no TRIGGER")
    return Verdict(True, f"{len(found)} TRIGGER lines", found)


def first_commit_scope(name: str, runner: Runner) -> tuple[str, ...]:
    """``("--since", "<hash>~1")`` for the change's first commit, or ``("--since", "HEAD")``."""
    paths = (f"openspec/changes/{name}", f"openspec/changes/archive/*-{name}")
    argv = ("git", "log", "--reverse", "--format=%h", "--", *paths)
    done = runner(argv, stdout=subprocess.PIPE, text=True, check=False)
    hashes = done.stdout.split()
    return ("--since", f"{hashes[0]}~1") if hashes else ("--since", "HEAD")


def map_watched_paths() -> tuple[str, ...] | None:
    """The map's watched paths; None, with a ``flow report`` message, when they cannot be read."""
    from team_lib.repo_map import watched_paths

    try:
        return watched_paths()
    except ValueError as error:
        print(f"flow report: {error}", file=sys.stderr)
        return None


def newest_session(folder: Path) -> str | None:
    """The stem of the newest ``*.jsonl`` in ``folder`` by modification time, or None."""
    found = sorted(folder.glob("*.jsonl"), key=lambda path: path.stat().st_mtime)
    return found[-1].stem if found else None


def report(results: Sequence[Result], logs: Path) -> str:
    """One line per step, its detail lines indented, then the total line."""
    width = max(len(result.step.name) for result in results) + 2
    lines: list[str] = []
    for result in results:
        if result.status == "skip":
            lines.append(result.status.ljust(5) + " " + result.step.name)
            continue
        head = result.status.ljust(5) + " " + result.step.name.ljust(width)
        lines.append(f"{head}{result.seconds:6.1f}s  {result.verdict.summary}".rstrip())
        lines.extend(f"      {detail}".rstrip() for detail in result.verdict.details)
    passed = sum(result.status == "ok" for result in results)
    lines.append(f"{passed} of {len(results)} steps passed. Logs: {logs}")
    return "\n".join(lines)
