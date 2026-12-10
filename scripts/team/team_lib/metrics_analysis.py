"""The chart data of the code metrics record (ADR-44, design D7).

Nothing here reads a file: the notebook passes the rows of ``records.load("code-metrics.csv")``.
"""

from collections.abc import Sequence

from .csvfile import Row

Line = tuple[str, str, bool, list[float | None]]  # label, group, dashed, values
Panel = tuple[str, str, list[Line]]


def _runs(rows: Sequence[Row]) -> list[tuple[str, str]]:
    """The ``(time, change)`` of each run, in time order, each once."""
    return sorted({(row["time"], row["change"]) for row in rows})


def run_labels(rows: Sequence[Row]) -> list[str]:
    """The change name of each run, in time order."""
    return [change for _, change in _runs(rows)]


def _areas(rows: Sequence[Row]) -> list[str]:
    """The areas, in the order they first appear in the rows."""
    return list(dict.fromkeys(row["area"] for row in rows))


def _number(cell: str) -> float | None:
    return float(cell) if cell else None


def _line(
    rows: Sequence[Row],
    area: str,
    column: str,
    label: str,
    divisor: int = 1,
    dashed: bool = False,
) -> Line:
    """One value per run for ``column`` of ``area`` (its group), divided by ``divisor``.

    A run with no row for the area, or an empty cell, gives None.
    """
    cells = {(row["time"], row["change"]): row[column] for row in rows if row["area"] == area}
    values = [_number(cells.get(run, "")) for run in _runs(rows)]
    return label, area, dashed, [None if value is None else value / divisor for value in values]


def _has_figure(line: Line) -> bool:
    return any(value is not None for value in line[3])


def code_metric_panels(rows: Sequence[Row]) -> list[Panel]:
    """The panels of the code metrics figure: ``(title, unit, lines)``, a line per area figure."""
    areas = _areas(rows)
    covered = [area for area in areas if _has_figure(_line(rows, area, "statements", area))]
    return [
        (
            "Code lines (thousands)",
            "thousand lines",
            [_line(rows, area, "code", area, 1000) for area in areas],
        ),
        (
            "Cyclomatic complexity (cc) per function",
            "cc",
            [
                _line(rows, area, column, f"{area} {name}", dashed=name == "max")
                for area in areas
                for column, name in (("cc_mean", "mean"), ("cc_max", "max"))
            ],
        ),
        (
            "Maintainability index (mean per file)",
            "index",
            [_line(rows, area, "mi_mean", area) for area in areas],
        ),
        (
            "Coverage: statements and branches measured",
            "count",
            [
                _line(rows, area, column, f"{area} {column}", dashed=column == "branches")
                for area in covered
                for column in ("statements", "branches")
            ],
        ),
    ]
