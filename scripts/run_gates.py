"""Run every gate in one command and print one line per gate (ADR-19, B-39).

``uv sync`` runs first and alone; when it fails, the other gates are skipped. The others
run at the same time, each in its own subprocess. Each gate's full output goes to a log
file; the report shows each gate's status, time and summary (its last line, and for
pytest the coverage total), then the last 30 lines of every failed gate, then a total.

Usage: ``uv run python scripts/run_gates.py [--logs DIR] [--changed]``. With ``--changed``,
pytest runs only the test sets the changed files select (ADR-36). Exit 0 when every gate
passed, 1 otherwise, 2 on a usage error. A gate script: only the Lead edits it.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import time
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

from gate_sets import AREAS, changed_paths, coverage_options, pytest_argv, select

TAIL = 30
PYTEST = "pytest --cov"


@dataclass(frozen=True)
class Gate:
    """One gate: the short name the report shows, and the command it runs."""

    name: str
    argv: tuple[str, ...]


@dataclass(frozen=True)
class Result:
    """What one gate did: ``status`` is ``ok``, ``FAIL`` or ``skip``."""

    gate: Gate
    status: str
    seconds: float
    output: str


# Equal to the profile's Gates, in order (a unit test checks it).
GATES = (
    Gate("uv sync", ("uv", "sync")),
    Gate("ruff check", ("uv", "run", "ruff", "check", "--no-cache")),
    Gate("ruff format --check", ("uv", "run", "ruff", "format", "--check", "--no-cache")),
    Gate("mypy", ("uv", "run", "mypy")),
    Gate("secret scan", ("uv", "run", "python", "scripts/secret_scan.py")),
    Gate(PYTEST, ("uv", "run", "pytest", "--cov", "--numprocesses=auto", "--dist=loadfile")),
    Gate("traceability", ("uv", "run", "python", "scripts/check_traceability.py")),
    Gate("openspec validate", ("openspec", "validate", "--all", "--strict")),
)


def run_gate(gate: Gate, cwd: Path, log: Path) -> Result:
    """Run one gate in ``cwd`` with the caller's environment and write its output to ``log``."""
    start = time.monotonic()
    try:
        done = subprocess.run(
            gate.argv,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        status = "ok" if done.returncode == 0 else "FAIL"
        output = done.stdout
    except OSError as error:  # the program is missing or cannot be started
        status, output = "FAIL", f"cannot run {gate.argv[0]}: {error}\n"
    seconds = time.monotonic() - start
    log.write_text(output, encoding="utf-8")
    return Result(gate, status, seconds, output)


def run_all(gates: Sequence[Gate], cwd: Path, logs: Path) -> list[Result]:
    """Run gates[0] alone, then the rest in parallel; results in the given order."""
    first = run_gate(gates[0], cwd, _log(logs, 1, gates[0]))
    rest = gates[1:]
    if first.status != "ok":
        return [first] + [Result(gate, "skip", 0.0, "") for gate in rest]
    with ThreadPoolExecutor(max_workers=max(len(rest), 1)) as pool:
        futures = [
            pool.submit(run_gate, gate, cwd, _log(logs, number, gate))
            for number, gate in enumerate(rest, start=2)
        ]
        return [first] + [future.result() for future in futures]


def _log(logs: Path, number: int, gate: Gate) -> Path:
    """The log file of the gate at position ``number``, counted from 1."""
    slug = re.sub(r"[^\w.+-]+", "-", gate.name)
    return logs / f"{number}-{slug}.log"


def summary(result: Result) -> str:
    """The gate's last non-empty line, without surrounding ``=``; pytest adds its total."""
    lines = [line.strip().strip("=").strip() for line in result.output.splitlines()]
    lines = [line for line in lines if line]
    last = lines[-1] if lines else ""
    if result.gate.name == PYTEST:
        totals = [" ".join(line.split()) for line in lines if line.startswith("TOTAL")]
        if totals:
            return f"{last} | {totals[-1]}"
    return last


def report(results: Sequence[Result], logs: Path) -> str:
    """One line per gate, then the tail of each failed gate, then the total line."""
    width = max(len(result.gate.name) for result in results) + 2
    lines = [_line(result, width) for result in results]
    for result in results:
        if result.status == "FAIL":
            lines.append(f"--- {result.gate.name} (last {TAIL} lines) ---")
            lines.extend(result.output.splitlines()[-TAIL:])
    passed = sum(result.status == "ok" for result in results)
    lines.append(f"{passed} of {len(results)} gates passed. Logs: {logs}")
    return "\n".join(lines)


def _line(result: Result, width: int) -> str:
    if result.status == "skip":
        return result.status.ljust(5) + " " + result.gate.name
    line = result.status.ljust(5) + " " + result.gate.name.ljust(width) + f"{result.seconds:6.1f}s"
    return f"{line}  {summary(result)}".rstrip()


COVERAGE_NOTES: dict[tuple[str, ...], str] = {
    ("--cov=tq",): "; coverage of tq only",
    ("--cov=scripts",): "; coverage of scripts only",
    ("--cov=scripts/team",): "; coverage of scripts/team only",
    ("--cov=tq", "--cov=scripts/team"): "; coverage of tq and scripts/team only",
    ("--no-cov",): "; no coverage",
}


def sets_line(areas: frozenset[str], paths: Sequence[str] | None) -> str:
    """The line that tells which test sets ``--changed`` runs and why."""
    if areas >= frozenset(AREAS):
        names = "all"
    else:
        names = ", ".join([area for area in AREAS if area in areas] + ["shared"])
    if paths is None:
        return f"Test sets: {names} (git could not list the changed files)"
    if not paths:
        return f"Test sets: {names} (no changed files)"
    noun = "file" if len(paths) == 1 else "files"
    note = COVERAGE_NOTES.get(coverage_options(areas), "")
    return f"Test sets: {names} (selected by {len(paths)} changed {noun}{note})"


def main(argv: Sequence[str] | None = None) -> int:
    """Run the gates, print the report, and return the exit status."""
    parser = argparse.ArgumentParser(description="Run every gate and print a summary.")
    parser.add_argument("--logs", help="folder for the gates' full output (default: a new one)")
    parser.add_argument(
        "--changed",
        action="store_true",
        help="pytest runs only the test sets your uncommitted changes select; "
        "the other gates run in full",
    )
    args = parser.parse_args(argv)
    logs = Path(args.logs) if args.logs else Path(tempfile.mkdtemp(prefix="gates-"))
    logs.mkdir(parents=True, exist_ok=True)
    gates: tuple[Gate, ...] = GATES
    if args.changed:
        paths = changed_paths(Path.cwd())
        areas = select(paths or ())  # None (git failed) selects every area
        print(sets_line(areas, paths))
        gates = tuple(
            replace(gate, argv=pytest_argv(areas)) if gate.name == PYTEST else gate
            for gate in GATES
        )
    results = run_all(gates, Path.cwd(), logs)
    print(report(results, logs))
    return 0 if all(result.status == "ok" for result in results) else 1


if __name__ == "__main__":
    sys.exit(main())
