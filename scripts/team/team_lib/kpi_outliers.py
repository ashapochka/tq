"""The outliers: the agent runs, tests and QA scenarios far above their median.

Part of ``kpis.py``, which re-exports ``outliers`` and ``outlier_tables``.
"""

import statistics
from collections.abc import Callable
from dataclasses import dataclass

from .csvfile import Row

TIMES = "\N{MULTIPLICATION SIGN}"  # written by name: the linter flags the sign in a string


def _median_above_zero(items: list[tuple[str, float]]) -> float | None:
    """Return the median of the values above 0, or None when no value is above 0."""
    above_zero = [value for _, value in items if value > 0]
    return statistics.median(above_zero) if above_zero else None


def outliers(
    items: list[tuple[str, float]], factor: float, top: int
) -> list[tuple[str, float, float]]:
    """Return the items at least ``factor`` times the median, as (label, value, ratio)."""
    median = _median_above_zero(items)
    if median is None:
        return []
    found = [(label, value, value / median) for label, value in items if value >= factor * median]
    found.sort(key=lambda item: (-item[1], item[0]))
    return found[:top]


def _escape(text: str) -> str:
    """Write a ``|`` inside a table cell so it does not end the cell."""
    return text.replace("|", "\\|")


@dataclass(frozen=True)
class _Part:
    """One table of the outliers: its title, its unit and how a row shows its text cells."""

    title: str
    extra: str
    unit: str
    digits: int
    head: list[str]  # the text columns; the value and ratio columns follow
    value_head: str
    cells: Callable[[Row], list[str]]


def _table(part: _Part, found: list[tuple[str, float, float]], rows: dict[str, Row]) -> list[str]:
    head = [*part.head, part.value_head, f"{TIMES} median"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(part.head) + "---:|---:|"]
    for label, value, ratio in found:
        cells = [_escape(cell) for cell in part.cells(rows[label])]
        cells += [f"{value:.{part.digits}f}", f"{ratio:.0f}{TIMES}"]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def _part(
    part: _Part, rows: dict[str, Row], items: list[tuple[str, float]], factor: float, top: int
) -> list[str]:
    """One part of the outlier tables: its caption, then its table or the note of none."""
    median = _median_above_zero(items)
    if median is None:
        return [f"**{part.title}{part.extra}:** no times recorded."]
    caption = (
        f"**{part.title}{part.extra}:** median {median:.{part.digits}f} {part.unit}, "
        f"at {factor:g}{TIMES} the median or more (at most {top} shown)."
    )
    found = outliers(items, factor, top)
    if not found:
        return [caption, "", f"_None at {factor:g}{TIMES} the median or more._"]
    return [caption, "", *_table(part, found, rows)]


def _test_cells(row: Row) -> list[str]:
    """The name and file of a test id such as ``tests_root/unit/test_a.py::test_one_two``.

    The file is shown without the id's first path part, whatever it is.
    """
    path, found, name = row["test"].partition("::")
    if not found:
        return [row["test"], "-"]
    words, bracket, parameters = name.removeprefix("test_").partition("[")
    file = f"`{path.split('/', 1)[-1]}`"
    return [words.replace("_", " ") + bracket + parameters, file]


def _label_runs(row: Row) -> str:
    return f"{row['agent']}, {row['change']}"


def _label_tests(row: Row) -> str:
    return row["test"]


def _label_scenarios(row: Row) -> str:
    return row["id"]


def _run_cells(row: Row) -> list[str]:
    return [row["agent"], row["change"]]


def _scenario_cells(row: Row) -> list[str]:
    return [row["id"], row["title"], ", ".join(row["areas"].split())]


def _section(
    part: _Part, rows: list[Row], label: Callable[[Row], str], key: str, factor: float, top: int
) -> list[str]:
    items = [(label(row), float(row[key])) for row in rows]
    return _part(part, {label(row): row for row in rows}, items, factor, top)


def outlier_tables(
    times: list[Row], tests: list[Row], qa: list[Row], changes: list[str], factor: float, top: int
) -> list[str]:
    """Return Markdown for the outliers of the runs of ``changes``, of the tests and of the QA."""
    runs = [row for row in times if row["change"] in changes]
    runs_part = _Part(
        f"Agent runs of the last {len(changes)} changes",
        "",
        "min",
        1,
        ["Role", "Change"],
        "Minutes",
        _run_cells,
    )
    tests_part = _Part(
        "Tests", " (one serial run)", "s", 2, ["Test", "File"], "Seconds", _test_cells
    )
    qa_part = _Part(
        "QA scenarios", "", "s", 2, ["Scenario", "Title", "Areas"], "Seconds", _scenario_cells
    )
    return [
        *_section(runs_part, runs, _label_runs, "minutes", factor, top),
        "",
        *_section(
            tests_part, [r for r in tests if r["seconds"]], _label_tests, "seconds", factor, top
        ),
        "",
        *_section(
            qa_part, [r for r in qa if r["seconds"]], _label_scenarios, "seconds", factor, top
        ),
    ]
