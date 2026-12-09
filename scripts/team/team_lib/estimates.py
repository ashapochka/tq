"""Read the estimates record, ``docs/team/estimates.md``: one table row per archived change."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import TypeVar

T = TypeVar("T")

HEADER = [
    "Change", "Archived", "Size", "Kind", "Groups", "Files",
    "Estimate USD", "Actual USD", "Estimate min", "Actual min",
]  # fmt: skip
EN_DASH = chr(0x2013)
DASHES = ("-", EN_DASH)  # a hyphen or an en dash means "not recorded"
RANGE_DASH = f"[-{EN_DASH}]"
INTEGER = r"\d+"
DECIMAL = r"\d+(?:\.\d+)?"
KINDS = ("team", "other")
COPY_BOUNDARY = "copy boundary"  # a row with this Change cell drops every row above it
DATE_PREFIX = re.compile(r"^\d{4}-\d{2}-\d{2}-")


@dataclass(frozen=True)
class Estimate:
    """One archived change: its estimate ranges and its actual cost and minutes."""

    change: str
    archived: str
    size: str | None
    groups: int | None
    files: int | None
    cost_low: float | None
    cost_high: float | None
    cost: float | None
    minutes_low: int | None
    minutes_high: int | None
    minutes: int | None
    kind: str | None = None  # team or other; None when not recorded


def _value(cell: str, number: str, convert: Callable[[str], T]) -> T | None:
    if cell in DASHES:
        return None
    if not re.fullmatch(number, cell):
        raise ValueError(f"'{cell}' is not a dash or a number")
    return convert(cell)


def _span(cell: str, number: str, convert: Callable[[str], T]) -> tuple[T | None, T | None]:
    if cell in DASHES:
        return None, None
    found = re.fullmatch(f"({number}){RANGE_DASH}({number})", cell)
    if not found:
        raise ValueError(f"'{cell}' is not a dash or a range")
    return convert(found.group(1)), convert(found.group(2))


def _kind(cell: str) -> str | None:
    if cell in DASHES:
        return None
    if cell not in KINDS:
        raise ValueError(f"'{cell}' is not team, other or a dash")
    return cell


def _estimate(cells: list[str]) -> Estimate:
    if len(cells) != len(HEADER):
        raise ValueError(f"{len(cells)} cells, expected {len(HEADER)}")
    cost_low, cost_high = _span(cells[6], DECIMAL, float)
    minutes_low, minutes_high = _span(cells[8], INTEGER, int)
    return Estimate(
        change=DATE_PREFIX.sub("", cells[0]),
        archived=cells[1],
        size=None if cells[2] in DASHES else cells[2],
        groups=_value(cells[4], INTEGER, int),
        files=_value(cells[5], INTEGER, int),
        cost_low=cost_low,
        cost_high=cost_high,
        cost=_value(cells[7], DECIMAL, float),
        minutes_low=minutes_low,
        minutes_high=minutes_high,
        minutes=_value(cells[9], INTEGER, int),
        kind=_kind(cells[3]),
    )


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def read_estimates(path: Path) -> list[Estimate]:
    """Return the rows of the record's table after the last ``copy boundary`` row, in order.

    Every row is returned when the table has no such row.

    Raises:
        OSError: the file cannot be read.
        ValueError: a row is malformed; the message is ``<path>: line <n>: <reason>``.
    """
    estimates: list[Estimate] = []
    in_table = False
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not in_table:
            in_table = line.startswith("|") and _cells(line) == HEADER
        elif not line.startswith("|"):
            break
        elif not line.startswith("|--"):
            cells = _cells(line)
            if cells[0] == COPY_BOUNDARY:
                estimates.clear()
                continue
            try:
                estimates.append(_estimate(cells))
            except ValueError as error:
                raise ValueError(f"{path}: line {number}: {error}") from None
    return estimates


def append_boundary(text: str, day: date) -> str:
    """Return ``text`` with a copy boundary row after the table's last row.

    Raises:
        ValueError: the text has no line equal to the table's header.
    """
    lines = text.splitlines()
    starts = [n for n, line in enumerate(lines) if line.startswith("|") and _cells(line) == HEADER]
    if not starts:
        raise ValueError("no estimates table: the header line is missing")
    end = starts[0] + 1
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    dashes = " | ".join([EN_DASH] * (len(HEADER) - 2))
    lines.insert(end, f"| {COPY_BOUNDARY} | {day.isoformat()} | {dashes} |")
    newline = "\r\n" if "\r\n" in text else "\n"
    return newline.join(lines) + newline
