"""The team's KPIs: per window of changes (the table), per change (G2's lines), and the outliers.

Pure functions over the rows the record readers return. The targets and time boxes come
from ``kpi_records.py``; how each KPI is measured is in ``docs/team/kpis.md``. The values
live in ``kpi_measure.py``, the lines of one change in ``kpi_lines.py`` and the outliers in
``kpi_outliers.py``; this module is the one name the notebook and ``agent_costs.py`` use.
"""

from .estimates import Estimate
from .kpi_lines import change_lines
from .kpi_measure import Records, cost, judge, measure, show, target_text
from .kpi_outliers import outlier_tables, outliers
from .kpi_records import Target

__all__ = [
    "Records",
    "change_lines",
    "cost",
    "judge",
    "measure",
    "outlier_tables",
    "outliers",
    "show",
    "table",
    "target_text",
    "window_numbers",
    "windows",
]


def windows(estimates: list[Estimate], size: int) -> list[list[Estimate]]:
    """Cut the rows into runs of ``size`` counted back from the last, oldest first."""
    ends = reversed(range(len(estimates), 0, -size))
    return [estimates[max(end - size, 0) : end] for end in ends]


def cell(target: Target, value: float | None) -> str:
    """Return a value as the tables show it: with ✓ or ✗ against a target, a dash for no data."""
    verdict = judge(target, value)
    if verdict == "no data":
        return "-"
    text = show(target.unit, value)
    if verdict == "trend":
        return text
    return f"{text} ✓" if verdict == "met" else f"**{text} ✗**"


def window_numbers(first: int, last: int) -> str:
    """Return the change numbers of a window: ``3`` for one change, ``3-10`` for a range."""
    return str(first) if first == last else f"{first}-{last}"


def _heading(first: int, last: int, newest: bool) -> str:
    notes = ["1 change"] * (first == last) + ["newest"] * newest
    return window_numbers(first, last) + (f" ({', '.join(notes)})" if notes else "")


def _summary(targets: list[Target], values: dict[str, float | None], first: int, last: int) -> str:
    verdicts = [judge(target, values[target.key]) for target in targets]
    failed = [
        target.name
        for target, verdict in zip(targets, verdicts, strict=True)
        if verdict == "not met"
    ]
    missed = f"{len(failed)} not met" + (f" ({', '.join(failed)})" if failed else "")
    return (
        f"**Newest window, changes {window_numbers(first, last)}:** {verdicts.count('met')} met, "
        f"{missed}, {verdicts.count('no data')} without data, {verdicts.count('trend')} trend."
    )


def table(records: Records, targets: list[Target], boxes: dict[str, int], size: int) -> list[str]:
    """Return Markdown: the newest window's summary, a row per KPI, a column per window."""
    cuts = windows(records.estimates, size)
    if not cuts:
        rows = [f"| {target.name} | {target_text(target)} |" for target in targets]
        return ["| KPI | Target |", "|---|---|", *rows]
    headings: list[str] = []
    measured: list[dict[str, float | None]] = []
    first = 1
    for index, window in enumerate(cuts):
        last = first + len(window) - 1
        headings.append(_heading(first, last, index == len(cuts) - 1))
        measured.append(measure(records, window, boxes))
        newest = _summary(targets, measured[-1], first, last)
        first = last + 1
    lines = [
        newest,
        "",
        "| " + " | ".join(["KPI", "Target", *headings]) + " |",
        "|---|---|" + "---:|" * len(headings),
    ]
    for target in targets:
        cells = [cell(target, values[target.key]) for values in measured]
        lines.append("| " + " | ".join([target.name, target_text(target), *cells]) + " |")
    legend = (
        "✓ met, ✗ not met, - no data; trend: no target yet. "
        f"Each column is a window of {size} changes of the estimates record, counted from 1, "
        "oldest first; the oldest may hold fewer."
    )
    return [*lines, "", legend]
