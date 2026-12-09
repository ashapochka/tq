"""The QA run log's headings: the check, the next heading and the commit field (B-160).

The QA engineer used to type a heading by hand and got it wrong; ``qa_run.py --log-heading``
writes it and ``--check-log`` checks the log.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

LOG_HEADING = re.compile(r"^## (R-\d{2,}) (\d{4}-\d{2}-\d{2}) \| trigger: (.+) \| commit: (\S+)$")
GIT_TIMEOUT = 30.0


class RunLogError(ValueError):
    """A run-log failure the runner reports in one line."""


def check_log(text: str) -> list[str]:
    """Run-log headings have the agreed shape, unique and ascending IDs."""
    problems = []
    last = 0
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if not line.startswith("## "):
            continue
        match = LOG_HEADING.match(line)
        if match is None:
            problems.append(f"bad run heading: {line!r}")
            continue
        number = int(match.group(1)[2:])
        if number <= last:
            problems.append(f"{match.group(1)}: run IDs must increase")
        last = number
        if not (index + 1 < len(lines) and lines[index + 1].startswith("- scope:")):
            problems.append(f"{match.group(1)}: no '- scope:' line under the heading")
    return problems


def clean_trigger(trigger: str) -> str:
    """The trigger without its outer spaces; it must be one non-empty line."""
    trigger = trigger.strip()
    if not trigger or len(trigger.splitlines()) != 1:
        raise RunLogError("the trigger must be one non-empty line")
    return trigger


def next_heading(text: str, day: str, trigger: str, commit: str) -> str:
    """The heading of the next run: one more than the highest number in ``text``."""
    trigger = clean_trigger(trigger)
    numbers = [int(m.group(1)[2:]) for line in text.splitlines() if (m := LOG_HEADING.match(line))]
    number = max(numbers, default=0) + 1
    return f"## R-{number:02d} {day} | trigger: {trigger} | commit: {commit}"


def read_log(log: Path) -> str:
    """The text of ``log``; a missing or unreadable file is a ``RunLogError`` naming it."""
    try:
        return log.read_text("utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise RunLogError(f"cannot read {log}: {error}") from error


def append_heading(log: Path, day: str, trigger: str, commit: str) -> str:
    """Append the next heading to ``log``, after one blank line; return the heading."""
    return _write_heading(log, read_log(log), day, trigger, commit)


def _write_heading(log: Path, text: str, day: str, trigger: str, commit: str) -> str:
    heading = next_heading(text, day, trigger, commit)
    log.write_text(f"{text.rstrip()}\n\n{heading}\n", encoding="utf-8")
    return heading


def add_heading(log: Path, repo: Path, day: str, trigger: str) -> str:
    """Append the heading for a run now.

    A missing log or a bad trigger is refused before git is asked.
    """
    text = read_log(log)
    trigger = clean_trigger(trigger)
    commit = log_commit(repo)
    return _write_heading(log, text, day, trigger, commit)


def _git(repo: Path, *args: str) -> str:
    try:
        done = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            check=True,
            timeout=GIT_TIMEOUT,
        )
    except subprocess.CalledProcessError as error:
        lines = (error.stderr or "").strip().splitlines()
        detail = lines[0] if lines else f"exit {error.returncode}"
        raise RunLogError(f"git {' '.join(args)}: {detail}") from error
    except subprocess.TimeoutExpired as error:
        raise RunLogError(f"git {' '.join(args)}: timed out after {GIT_TIMEOUT:g}s") from error
    return done.stdout.strip()


def log_commit(repo: Path) -> str:
    """``working-tree`` when files outside ``qa`` differ from HEAD, else the short commit."""
    if _git(repo, "status", "--porcelain", "--", ".", ":!qa"):
        return "working-tree"
    return _git(repo, "rev-parse", "--short", "HEAD")
