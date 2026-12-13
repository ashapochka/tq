"""The phase guard's reading of a change's acceptance report (ADR-42): whether CLOSE may
open. The user's "accept" opens it, or, in a run the user picked, the report's last line
(L-73); a line that lists an open security blocker holds it after either (B-172).
Standard library only. A guard script: the Lead's lane.
"""

from __future__ import annotations

import re
from pathlib import Path

import guard_phase_record as state

RUN_ACCEPTANCE = "Accepted by the Lead under L-73."  # the last line of a picked run's report
BLOCKER = "Open security blocker:"  # starts a report's line while a blocker is open
WAIVED = "Security blocker waived by the user:"  # starts a report's line once the user waived it
LIST_MARK = re.compile(r"(?:[-*+]|\d+\.)\s+")  # a list item's mark: -, *, + or 1., then spaces


def accepted(change: str, session: state.State, project: Path) -> bool:
    """True when the change's acceptance report exists and the user accepted it, or, in a
    run the user picked (L-73), the report's last line is the Lead's acceptance and no
    blocker was waived: only the user waives one, so a waiver takes the user's "accept"."""
    lines = report_lines(change, project)
    if lines is None:
        return False
    if session.get("accepted") == change:
        return True
    if waived_blocker(change, project):
        return False
    return session.get("run") is True and lines[-1:] == [RUN_ACCEPTANCE]


def open_blocker(change: str, project: Path) -> bool:
    """True when the acceptance report lists an open security blocker: it holds CLOSE even
    after an acceptance, until the Lead rewrites the line as fixed or waived by the user."""
    return any(starts_with(line, BLOCKER) for line in report_lines(change, project) or [])


def waived_blocker(change: str, project: Path) -> bool:
    """True when the acceptance report lists a security blocker the user waived."""
    return any(starts_with(line, WAIVED) for line in report_lines(change, project) or [])


def starts_with(line: str, phrase: str) -> bool:
    """True when the line starts with the phrase, after bold marks (``**``) and an optional
    list mark (LIST_MARK): a sentence that only mentions the phrase does not. The records
    check of the security reviews reads acceptance lines with it too."""
    text = line.replace("**", "")
    mark = LIST_MARK.match(text)
    if mark:
        text = text[mark.end() :]
    return text.startswith(phrase)


def report_lines(change: str, project: Path) -> list[str] | None:
    """The acceptance report's non-blank lines, stripped, or None when it does not exist."""
    report = project / "openspec" / "changes" / change / "acceptance.md"
    if not report.is_file():
        return None
    text = report.read_text(encoding="utf-8", errors="replace")
    return [line.strip() for line in text.splitlines() if line.strip()]
