"""The per-role KPIs of one window of changes: findings kept, runs per group, overruns, cost.

Pure functions over the rows the record readers return; how each KPI is measured is in
``docs/team/kpis.md`` (Agent KPIs). ``agent_kpis.py`` wires them to the ``roles`` action.
"""

import re
import statistics

from .csvfile import Row
from .estimates import Estimate
from .kpi_measure import Records, cost, over, runs_of
from .kpi_records import AGENT_KEYS, Target
from .kpis import cell, window_numbers, windows

Reviews = dict[str, list[tuple[str, int, int]]]  # per change: (checker, findings, dismissed)
TASK = re.compile(r"(\d+)\.\d+")
MARKS = (
    "✓ met, ✗ not met, - does not apply to the role (its Roles cell in the KPI record) "
    "or no data; trend: no target yet."
)
TREND_MARKS = "`-` does not apply to the role (its Roles cell in the KPI record) or no data."
TAIL = (
    "Rows follow the KPI record's time-box table, then the other roles by name; "
    "a role with no run in the window is left out; overruns count against the role's "
    "time box, or `other`'s for a role the KPI record does not list."
)


def _findings_kept(role: str, names: set[str], reviews: Reviews) -> float | None:
    counts = [
        (f, min(d, f)) for name in names for who, f, d in reviews.get(name, []) if who == role
    ]
    findings = sum(f for f, _ in counts)
    dismissed = sum(d for _, d in counts)
    return 100 * (findings - dismissed) / findings if findings else None


def _runs_per_group(runs: list[Row], work: list[Row]) -> float | None:
    """The runs that have tasks over the distinct (change, group) pairs they served."""
    tasks = {row["run_id"]: TASK.findall(row["tasks"]) for row in work}
    served = [(run["change"], tasks.get(run["run_id"], [])) for run in runs]
    pairs = {(change, group) for change, groups in served for group in groups}
    with_tasks = sum(1 for _, groups in served if groups)
    return with_tasks / len(pairs) if pairs else None


def role_measures(
    records: Records, changes: list[Estimate], boxes: dict[str, int], reviews: Reviews
) -> dict[str, dict[str, float | None]]:
    """Return the four KPIs of each role that has a run in the window ``changes``."""
    names = {c.change for c in changes}
    runs = runs_of(records, names)
    measured: dict[str, dict[str, float | None]] = {}
    for role in sorted({run["agent"] for run in runs}):
        own = [run for run in runs if run["agent"] == role]
        costs = [cost(r) for r in records.runs if r["agent"] == role and r["change"] in names]
        measured[role] = dict(
            zip(
                AGENT_KEYS,
                (
                    _findings_kept(role, names, reviews),
                    _runs_per_group(own, records.work),
                    100 * sum(over(run, boxes) for run in own) / len(own),
                    statistics.median(costs) if costs else None,
                ),
                strict=True,
            )
        )
    return measured


def order(roles: set[str], boxes: dict[str, int]) -> list[str]:
    """The roles of the time-box table in its order, then the others alphabetically."""
    return [role for role in boxes if role in roles] + sorted(roles - set(boxes))


def _cell(target: Target, role: str, value: float | None) -> str:
    """The cell of a KPI for a role; a dash when the KPI's Roles cell does not name the role."""
    roles = [name.strip() for name in target.owner.split(",")]
    if target.owner.strip() != "every role" and role not in roles:
        return "-"
    return cell(target, value)


def role_table(
    records: Records,
    targets: list[Target],
    boxes: dict[str, int],
    reviews: Reviews,
    size: int,
    back: int,
) -> list[str]:
    """Return Markdown: the heading of the window ``back`` before the newest, a row per role.

    The caller checks that the window exists (``0 <= back < len(windows)``).
    """
    cuts = windows(records.estimates, size)
    at = len(cuts) - 1 - back
    window = cuts[at]
    first = 1 + sum(len(cut) for cut in cuts[:at])
    numbers = window_numbers(first, first + len(window) - 1)
    runs = runs_of(records, {c.change for c in window})
    values = role_measures(records, window, boxes, reviews)
    by_key = {target.key: target for target in targets}
    roles = order(set(values), boxes)
    which = "Newest window" if back == 0 else "Window"
    noun = "1 role" if len(roles) == 1 else f"{len(roles)} roles"
    has_target = any(by_key[key].bound is not None for key in AGENT_KEYS)
    ending = "." if has_target else "; every KPI is a trend (no target yet)."
    lines = [
        f"**{which}, changes {numbers}:** {noun} with runs{ending}",
        "",
        "| Role | Runs | Findings kept | Runs per group | Role overruns | Cost per run |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for role in roles:
        count = sum(1 for run in runs if run["agent"] == role)
        cells = [_cell(by_key[key], role, values[role][key]) for key in AGENT_KEYS]
        lines.append("| " + " | ".join([role, str(count), *cells]) + " |")
    return [*lines, "", f"{MARKS if has_target else TREND_MARKS} {TAIL}"]
