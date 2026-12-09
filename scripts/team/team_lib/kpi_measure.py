"""The values of the KPIs over a window of changes, and how a value reads against its target.

Part of ``kpis.py`` (which re-exports ``Records``, ``measure``, ``judge`` and ``show``);
``kpi_lines.py`` reads the same helpers for one change.
"""

import statistics
from dataclasses import dataclass, field

from .csvfile import Row
from .estimates import Estimate
from .kpi_records import Target

MET = "met"
NOT_MET = "not met"


@dataclass(frozen=True)
class Records:
    """The records the KPIs are computed from."""

    estimates: list[Estimate]
    runs: list[Row]  # agent-runs.csv, the cost ledger
    times: list[Row]  # agent-times.csv
    calls: list[Row]  # lead-calls.csv
    defects: list[Row]  # defects.csv
    work: list[Row] = field(default_factory=list)  # work-records.csv


def cost(row: Row) -> float:
    """The cost of a ledger row; an empty cost counts 0."""
    return float(row["cost_usd"] or 0)


def pack_seconds(records: Records, names: set[str]) -> list[float]:
    """The seconds of the ``qa pack`` calls of these changes that have a time."""
    return [
        float(call["seconds"])
        for call in records.calls
        if call["kind"] == "qa pack" and call["change"] in names and call["seconds"]
    ]


def qa_engineer_minutes(records: Records, names: set[str]) -> list[float]:
    """The minutes of the QA engineer runs of these changes."""
    return [
        float(run["minutes"])
        for run in records.times
        if run["agent"] == "qa-engineer" and run["change"] in names
    ]


def runs_of(records: Records, names: set[str]) -> list[Row]:
    """The agent runs of these changes."""
    return [run for run in records.times if run["change"] in names]


def box(run: Row, boxes: dict[str, int]) -> int:
    """The time box of a run's role, in minutes."""
    return boxes.get(run["agent"], boxes["other"])


def over(run: Row, boxes: dict[str, int]) -> bool:
    """Whether the run lasted longer than its box."""
    return float(run["minutes"]) > box(run, boxes)


def _percent(hits: int, total: int) -> float | None:
    return 100 * hits / total if total else None


def _within(pairs: list[tuple[float | None, float | None]]) -> float | None:
    """The percent of the (actual, upper bound) pairs, those with both, with actual <= bound."""
    both = [(actual, high) for actual, high in pairs if actual is not None and high is not None]
    return _percent(sum(actual <= high for actual, high in both), len(both))


def _escapes(records: Records, names: set[str]) -> float | None:
    """The crash and wrong defects that escaped from these changes; None while none is traced."""
    if not any(defect["escaped"] for defect in records.defects):
        return None
    return float(
        sum(
            1
            for defect in records.defects
            if defect["escaped"] in names and defect["severity"] in ("crash", "wrong")
        )
    )


def _lead_share(records: Records, changes: list[Estimate], kind: str) -> float | None:
    """The percent of the cost of the changes of this kind that is the Lead's own.

    A change's Lead part is its actual cost less the cost of its agents' runs.
    """
    costed = [c for c in changes if c.kind == kind and c.cost is not None]
    names = {c.change for c in costed}
    total = sum(c.cost or 0 for c in costed)
    agents = sum(cost(run) for run in records.runs if run["change"] in names)
    return 100 * (total - agents) / total if total else None


def measure(
    records: Records, changes: list[Estimate], boxes: dict[str, int]
) -> dict[str, float | None]:
    """Return the value of each KPI for the window ``changes``; None where it has no data."""
    names = {c.change for c in changes}
    packs = pack_seconds(records, names)
    engineer = qa_engineer_minutes(records, names)
    runs = runs_of(records, names)
    return {
        "turnaround": _within([(c.minutes, c.minutes_high) for c in changes]),
        "cost": _within([(c.cost, c.cost_high) for c in changes]),
        "escapes": _escapes(records, names),
        "qa-pack": statistics.median(packs) if packs else None,
        "qa-engineer": max(engineer) if engineer else None,
        "lead-share-team": _lead_share(records, changes, "team"),
        "lead-share-other": _lead_share(records, changes, "other"),
        "overruns": _percent(sum(over(run, boxes) for run in runs), len(runs)),
    }


def judge(target: Target, value: float | None) -> str:
    """Return ``trend``, ``no data``, ``met`` or ``not met`` (the bound itself is met)."""
    if target.bound is None or target.value is None:
        return "trend"
    if value is None:
        return "no data"
    ok = value <= target.value if target.bound == "<=" else value >= target.value
    return MET if ok else NOT_MET


def show(unit: str, value: float | None) -> str:
    """Format a value with its unit; a dash when there is none."""
    if value is None:
        return "-"
    if unit == "%":
        return f"{value:.0f}%"
    if unit == "min":
        return f"{value:.1f} min"
    if unit == "$":
        return f"${value:.2f}"
    if unit == "runs":
        return f"{value:.1f} runs"
    if value == 1 and len(unit) > 1:
        unit = unit.removesuffix("s")  # "1 defect"; the one-letter unit "s" stays
    return f"{value:.0f} {unit}"


def target_text(target: Target) -> str:
    """The target as the table and the lines show it: ``≤ 150 s``, ``≥ 80%`` or ``trend``."""
    if target.bound is None or target.value is None:
        return "trend"
    if target.bound == "<=" and target.value == 0 and target.unit == "defects":
        return "0 defects"
    sign = "≤" if target.bound == "<=" else "≥"
    unit = target.unit if target.unit == "%" else f" {target.unit}"
    return f"{sign} {target.value:g}{unit}"
