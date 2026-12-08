"""Chart data from the cost ledger, the work records and the estimates record.

Pure functions over rows the record readers return: no file, no plotting. A chart's
labels come largest first unless a function says otherwise.
"""

from collections import defaultdict
from typing import TypeVar

from .csvfile import Row
from .estimates import Estimate

_T = TypeVar("_T")
DAY_LEGEND = ["Lead sessions", "agents"]
RECORD_STATES = ("yes", "missing", "malformed")
SEVERITIES = ("blocker", "major", "minor", "nit")


def ranked(totals: dict[str, float]) -> list[tuple[str, float]]:
    """Return the totals largest first, a tie by name."""
    return sorted(totals.items(), key=lambda item: (-item[1], item[0]))


def _last(items: list[_T], last: int) -> list[_T]:
    return items[max(len(items) - last, 0) :]


def _cost(row: Row) -> float:
    return float(row["cost_usd"] or 0)


def actual_costs(estimates: list[Estimate], last: int) -> list[tuple[str, float]]:
    """Return ``(change, cost)`` of the last ``last`` estimates with an actual cost."""
    return _last([(e.change, e.cost) for e in estimates if e.cost is not None], last)


def last_changes(estimates: list[Estimate], last: int) -> dict[str, int]:
    """Return the window: the last ``last`` changes with actual minutes, to their minutes."""
    return dict(_last([(e.change, e.minutes) for e in estimates if e.minutes is not None], last))


def cost_by(rows: list[Row], field: str) -> list[tuple[str, float]]:
    """Return the ledger's cost summed by ``field``; a row without a cost counts 0."""
    totals: defaultdict[str, float] = defaultdict(float)
    for row in rows:
        totals[row[field]] += _cost(row)
    return ranked(totals)


def cost_per_day(rows: list[Row]) -> list[tuple[str, list[float]]]:
    """Return ``(date, [lead, agents])`` in date order, the stacks of ``DAY_LEGEND``."""
    days: defaultdict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for row in rows:
        stack = 0 if row["agent"] == "lead" else 1
        days[row["date"]][stack] += _cost(row)
    return sorted(days.items())


def runs_by_record(records: list[Row]) -> list[tuple[str, dict[str, int]]]:
    """Return per agent the runs by work record state, the most runs first."""
    counts = {row["agent"]: dict.fromkeys(RECORD_STATES, 0) for row in records}
    for row in records:
        counts[row["agent"]][row["record"]] += 1
    return sorted(counts.items(), key=lambda item: (-sum(item[1].values()), item[0]))


def findings_by_severity(records: list[Row]) -> list[tuple[str, dict[str, int]]]:
    """Return per agent with a finding its count by severity (``F-01:minor`` is minor)."""
    counts: dict[str, dict[str, int]] = {}
    for row in records:
        for finding in row["findings"].split():
            by_severity = counts.setdefault(row["agent"], dict.fromkeys(SEVERITIES, 0))
            severity = finding.rpartition(":")[2]
            by_severity[severity] = by_severity.get(severity, 0) + 1
    return sorted(counts.items(), key=lambda item: (-sum(item[1].values()), item[0]))


def as_stacks(
    counts: list[tuple[str, dict[str, int]]],
) -> tuple[list[str], list[tuple[str, list[float]]]]:
    """Return the keys (largest total first, a tie by name) and each label's counts in order."""
    totals: defaultdict[str, float] = defaultdict(float)
    for _, by_key in counts:
        for key, count in by_key.items():
            totals[key] += count
    keys = [key for key, _ in ranked(totals)]
    return keys, [(label, [float(by_key.get(k, 0)) for k in keys]) for label, by_key in counts]


def range_and_actual(estimate: Estimate, measure: str) -> tuple[float, float, float] | None:
    """Return ``(low, high, actual)`` of ``measure``, or ``None`` if one is missing."""
    if measure == "cost":
        low, high, actual = estimate.cost_low, estimate.cost_high, estimate.cost
    else:
        low, high, actual = estimate.minutes_low, estimate.minutes_high, estimate.minutes
    if low is None or high is None or actual is None:
        return None
    return float(low), float(high), float(actual)


def estimate_outcomes(estimates: list[Estimate]) -> dict[str, dict[str, int]]:
    """Count the estimates whose actual came in below, inside (bounds included) or above."""
    outcomes = {m: {"below": 0, "inside": 0, "above": 0} for m in ("cost", "minutes")}
    for measure, counts in outcomes.items():
        for estimate in estimates:
            found = range_and_actual(estimate, measure)
            if found is not None:
                low, high, actual = found
                counts["below" if actual < low else "above" if actual > high else "inside"] += 1
    return outcomes


def outcome_lines(estimates: list[Estimate]) -> list[str]:
    """Return one line per measure, ``cost`` first: ``cost: 1 below, 2 inside, 1 above``."""
    return [
        f"{measure}: {c['below']} below, {c['inside']} inside, {c['above']} above"
        for measure, c in estimate_outcomes(estimates).items()
    ]


def ranges(
    estimates: list[Estimate], measure: str, last: int
) -> list[tuple[str, float, float, float]]:
    """Return ``(change, low, high, actual)`` of the last ``last`` with all three."""
    found = [(e.change, range_and_actual(e, measure)) for e in estimates]
    return _last([(c, *r) for c, r in found if r is not None], last)
