"""How far the actual cost and time of changes fall from their estimate ranges.

Pure functions over the rows of the estimates record: the spread of one window, the
correction factor the retro sets, and the table lines ``agent_costs.py bias`` prints.
"""

import statistics
from dataclasses import dataclass

from . import analysis, kpis
from .estimates import Estimate

WINDOW = 10
LOW_LIMIT = 0.80
HIGH_LIMIT = 1.25

LEGEND = (
    "Ratio: the median of the actual over the middle of its estimate's range, among the "
    "window's changes with both. Below, inside and above: the actual against the range."
)


@dataclass(frozen=True)
class Spread:
    """Where the actuals of a window fall against their ranges, and their median ratio."""

    below: int
    inside: int
    above: int
    ratio: float | None


def spread(window: list[Estimate], measure: str) -> Spread:
    """Count the actuals below, inside and above their range; ``measure`` is cost or minutes.

    Only rows with both an actual and a range count; the bounds belong to "inside".
    """
    below = inside = above = 0
    ratios: list[float] = []
    for row in window:
        found = analysis.range_and_actual(row, measure)
        if found is None:
            continue
        low, high, actual = found
        if actual < low:
            below += 1
        elif actual > high:
            above += 1
        else:
            inside += 1
        if low + high > 0:
            ratios.append(actual / ((low + high) / 2))
    return Spread(below, inside, above, statistics.median(ratios) if ratios else None)


def correction(ratios: list[float | None]) -> float | None:
    """Return the factor for the next estimates, or ``None`` when the bias is not clear.

    The two newest ratios must both be below 0.80 or both above 1.25; the factor is the
    one closer to 1.
    """
    if len(ratios) < 2:
        return None
    older, newer = ratios[-2:]
    if older is None or newer is None:
        return None
    if round(older, 2) < LOW_LIMIT and round(newer, 2) < LOW_LIMIT:
        return max(older, newer)
    if round(older, 2) > HIGH_LIMIT and round(newer, 2) > HIGH_LIMIT:
        return min(older, newer)
    return None


def _correction_line(name: str, ratios: list[float | None]) -> str:
    if len(ratios) < 2 or None in ratios[-2:]:
        return f"{name} correction: none (fewer than two windows have a ratio)."
    factor = correction(ratios)
    older, newer = f"{ratios[-2]:.2f}", f"{ratios[-1]:.2f}"
    seen = f"the two newest windows' ratios, {older} and {newer}"
    if factor is None:
        return f"{name} correction: none ({seen}, are not both below 0.80 or both above 1.25)."
    side = "below 0.80" if factor < 1 else "above 1.25"
    return f"{name} correction: x{factor:.2f} ({seen}, are both {side})."


def _ratio_text(ratio: float | None) -> str:
    return "-" if ratio is None else f"{ratio:.2f}"


def _counts(found: Spread) -> list[str]:
    return [str(found.below), str(found.inside), str(found.above), _ratio_text(found.ratio)]


def bias_lines(estimates: list[Estimate], size: int = WINDOW) -> list[str]:
    """Return the bias table, its legend and the two correction lines."""
    lines = [
        "| Changes | Cost below | Cost inside | Cost above | Cost ratio "
        "| Time below | Time inside | Time above | Time ratio |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    cost_ratios: list[float | None] = []
    time_ratios: list[float | None] = []
    last = 0
    for window in kpis.windows(estimates, size):
        first, last = last + 1, last + len(window)
        cost = spread(window, "cost")
        time = spread(window, "minutes")
        cost_ratios.append(cost.ratio)
        time_ratios.append(time.ratio)
        cells = [kpis.window_numbers(first, last), *_counts(cost), *_counts(time)]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", LEGEND, ""]
    lines += [_correction_line("Cost", cost_ratios), _correction_line("Time", time_ratios)]
    return lines
