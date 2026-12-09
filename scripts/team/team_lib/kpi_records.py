"""Read the KPI record, ``docs/team/kpis.md``, and a change's estimate in the work plan.

The work plan is the map's (map: work plan).

The KPI record holds three Markdown tables: the team's KPIs with their targets and owners,
the per-agent KPIs and the time boxes; the work plan's tables hold each planned change's
estimate. Each reader finds its table by its header line, skips the ``|---`` line, and
stops at the first line that does not start with ``|``.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from .estimates import DASHES, KINDS, RANGE_DASH

KPI_HEADER = ["Key", "KPI", "Measure", "Unit", "Target", "Grounded on", "Owner"]
AGENT_HEADER = ["Key", "KPI", "Measure", "Unit", "Target", "Roles"]
BOX_HEADER = ["Role", "Minutes"]
AGENT_KEYS = ("findings-kept", "runs-per-group", "role-overruns", "cost-per-run")
KEYS = (
    "turnaround",
    "cost",
    "escapes",
    "qa-pack",
    "qa-engineer",
    "lead-share-team",
    "lead-share-other",
    "overruns",
)
UNITS = ("%", "s", "min", "defects", "$", "runs")
PLAN_COLUMNS = ("Change", "Cost USD", "Time min")
BOUND = re.compile(r"(<=|>=) (\d+(?:\.\d+)?)")
NUMBER = r"\d+(?:\.\d+)?"


@dataclass(frozen=True)
class Target:
    """One KPI of the record: its target is ``bound`` and ``value``, or a trend (both None)."""

    key: str
    name: str
    unit: str
    bound: str | None
    value: float | None
    owner: str = ""  # the Owner cell of the KPI table, or the Roles cell of the agent table


@dataclass(frozen=True)
class PlanEstimate:
    """The estimate ranges of a planned change: cost in USD and time in minutes."""

    cost_low: float
    cost_high: float
    minutes_low: int
    minutes_high: int
    kind: str | None = None  # team or other; None when the table has no Kind column


Table = list[tuple[int, list[str]]]  # the rows of one table: line number and cells


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _tables(path: Path, wanted: tuple[str, ...]) -> list[tuple[list[str], Table]]:
    """Return each table whose header holds all the ``wanted`` cells, with its header cells."""
    found: list[tuple[list[str], Table]] = []
    header: list[str] | None = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if header is None:
            cells = _cells(line) if line.startswith("|") else []
            if all(name in cells for name in wanted):
                header = cells
                found.append((header, []))
        elif not line.startswith("|"):
            header = None
        elif not line.startswith("|--"):
            found[-1][1].append((number, _cells(line)))
    return found


def _fail(path: Path, number: int, reason: str) -> ValueError:
    return ValueError(f"{path}: line {number}: {reason}")


def _target(
    path: Path, number: int, cells: list[str], header: list[str], keys: tuple[str, ...], what: str
) -> Target:
    if len(cells) != len(header):
        raise _fail(path, number, f"{len(cells)} cells, expected {len(header)}")
    key, name, _, unit, cell, _ = cells[:6]
    if key not in keys:
        raise _fail(path, number, f"unknown {what} key '{key}'")
    if unit not in UNITS:
        raise _fail(path, number, f"unknown unit '{unit}'")
    owner = cells[-1]
    if cell == "-":
        return Target(key, name, unit, None, None, owner)
    found = BOUND.fullmatch(cell)
    if not found:
        raise _fail(path, number, f"'{cell}' is not '-' or a bound such as '<= 150'")
    return Target(key, name, unit, found.group(1), float(found.group(2)), owner)


def _read(path: Path, header: list[str], keys: tuple[str, ...], what: str) -> list[Target]:
    tables = [rows for found, rows in _tables(path, tuple(header)) if found == header]
    if not tables:
        raise ValueError(f"{path}: no {what} table")
    return [_target(path, number, cells, header, keys, what) for number, cells in tables[0]]


def read_targets(path: Path) -> list[Target]:
    """Return the KPIs of the record's table, in order.

    Raises:
        OSError: the file cannot be read.
        ValueError: a row is malformed or there is no table; the message names the path
            (and the line of a row).
    """
    return _read(path, KPI_HEADER, KEYS, "KPI")


def read_agent_kpis(path: Path) -> list[Target]:
    """Return the KPIs of the record's Agent KPIs table, in order (``owner`` is its Roles cell).

    Raises:
        OSError: the file cannot be read.
        ValueError: a row is malformed, there is no table or it lacks one of the four keys;
            the message names the path (and the line of a row).
    """
    targets = _read(path, AGENT_HEADER, AGENT_KEYS, "agent KPI")
    missing = [key for key in AGENT_KEYS if key not in {target.key for target in targets}]
    if missing:
        raise ValueError(f"{path}: no agent KPI '{missing[0]}'")
    return targets


def _minutes(path: Path, number: int, cells: list[str]) -> tuple[str, int]:
    if len(cells) != len(BOX_HEADER):
        raise _fail(path, number, f"{len(cells)} cells, expected {len(BOX_HEADER)}")
    if not re.fullmatch(r"\d+", cells[1]):
        raise _fail(path, number, f"'{cells[1]}' is not a whole number of minutes")
    return cells[0], int(cells[1])


def read_time_boxes(path: Path) -> dict[str, int]:
    """Return each role's time box in minutes; the role ``other`` must be there.

    Raises:
        OSError: the file cannot be read.
        ValueError: a row is malformed, or there is no table or no ``other`` row.
    """
    tables = [rows for header, rows in _tables(path, tuple(BOX_HEADER)) if header == BOX_HEADER]
    if not tables:
        raise ValueError(f"{path}: no time-box table")
    boxes = dict(_minutes(path, number, cells) for number, cells in tables[0])
    if "other" not in boxes:
        raise ValueError(f"{path}: the time-box table has no 'other' row")
    return boxes


def _range(path: Path, number: int, cell: str, digits: str) -> tuple[str, str]:
    found = re.fullmatch(f"({digits}){RANGE_DASH}({digits})", cell)
    if not found:
        raise _fail(path, number, f"'{cell}' is not a range")
    return found.group(1), found.group(2)


def _plan_kind(path: Path, number: int, cell: str) -> str | None:
    if cell == "" or cell in DASHES:
        return None
    if cell not in KINDS:
        raise _fail(path, number, f"'{cell}' is not team, other or a dash")
    return cell


def plan_estimate(path: Path, change: str) -> PlanEstimate | None:
    """Return the estimate of the first plan row of ``change``, or None if it has no row.

    Raises:
        OSError: the file cannot be read.
        ValueError: the row's cost or time is not a range (``<low>-<high>``), or its
            Kind cell is not team, other or a dash.
    """
    for header, rows in _tables(path, PLAN_COLUMNS):
        at = [header.index(name) for name in PLAN_COLUMNS]
        for number, cells in rows:
            padded = [*cells, *[""] * len(header)]  # a short row reads as empty cells
            if padded[at[0]] == change:
                cost = _range(path, number, padded[at[1]], NUMBER)
                minutes = _range(path, number, padded[at[2]], r"\d+")
                kind = None
                if "Kind" in header:
                    kind = _plan_kind(path, number, padded[header.index("Kind")])
                return PlanEstimate(
                    float(cost[0]), float(cost[1]), int(minutes[0]), int(minutes[1]), kind
                )
    return None
