"""The grammar of a work record: how its lines, items and findings are written.

``work.parse_record`` reads the block an agent ends its report with, with the
functions here. ``check_row`` checks the stored form of a row of
``work-records.csv``, so that a hand edit is found when the file is read.
"""

import re

from team_lib.csvfile import Row

KEYS = {"backlog", "tasks", "findings"}
LINE = re.compile(r"^- ([a-z]+): (.+)$")
BACKLOG_ITEM = re.compile(r"[A-Za-z]+-\d+")  # B-30
TASK = re.compile(r"\d+(\.\d+)*")  # 4.1 or 2
FINDING_ID = re.compile(r"[A-Za-z][A-Za-z0-9-]*")  # F-01, F1, D-07
SEVERITIES = {"blocker", "major", "minor"}
STATUSES = {"yes", "missing", "malformed"}


def _split(value: str) -> list[str]:
    """Split a comma-separated record value; ``none`` is empty, and so is a stray comma."""
    if value.lower() == "none":
        return []
    return [item for item in (part.strip() for part in value.split(",")) if item]


def _checked(items: list[str], pattern: re.Pattern[str]) -> tuple[str, ...]:
    """Return the items, or raise ValueError if one of them is not in the given form."""
    if not all(pattern.fullmatch(item) for item in items):
        raise ValueError("an item is not in its form")
    return tuple(items)


def _finding(name: str, severity: str) -> tuple[str, str]:
    """Return ``(id, severity)``; raise ValueError for an id or severity that is not valid."""
    if not FINDING_ID.fullmatch(name) or severity not in SEVERITIES:
        raise ValueError("a finding is an id and a severity")
    return name, severity


def backlog(value: str) -> tuple[str, ...]:
    """Read the ``backlog`` line value; raise ValueError for anything but ``B-30``-like items."""
    return _checked(_split(value), BACKLOG_ITEM)


def tasks(value: str) -> tuple[str, ...]:
    """Read the ``tasks`` line value; raise ValueError for anything but numbers joined by dots."""
    return _checked(_split(value), TASK)


def findings(value: str) -> tuple[tuple[str, str], ...]:
    """Read the ``findings`` line value, ``<id> <severity>`` each; raise ValueError otherwise.

    ``F-01:`` with a colon is refused.
    """
    result = []
    for text in _split(value):
        parts = text.split()
        if len(parts) != 2:
            raise ValueError("a finding is an id and a severity")
        result.append(_finding(parts[0], parts[1]))
    return tuple(result)


def block_values(lines: list[str]) -> dict[str, str]:
    """Return the value of each record line; raise ValueError unless there are exactly three."""
    values: dict[str, str] = {}
    for line in lines:
        if not line.strip() or line.startswith("```"):
            continue  # a fence or blank line around the block is not part of it
        match = LINE.match(line)
        if match is None or match.group(1) in values:
            raise ValueError("not a record line")
        values[match.group(1)] = match.group(2).strip()
    if set(values) != KEYS:
        raise ValueError("a line is missing or unknown")
    return values


def check_row(row: Row) -> None:
    """Raise ValueError unless ``backlog``, ``tasks``, ``findings`` and ``record`` of a stored
    row are in their stored form (findings as ``F-01:major``)."""
    _checked(row["backlog"].split(), BACKLOG_ITEM)
    _checked(row["tasks"].split(), TASK)
    for token in row["findings"].split():
        name, _, severity = token.partition(":")
        _finding(name, severity)
    if row["record"] not in STATUSES:
        raise ValueError("unknown record status")
