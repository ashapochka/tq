"""The code metrics record: one row per area per run (ADR-44, design D2)."""

from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from . import csvfile
from .code_metrics import AreaFigures
from .metrics_coverage import CoverageCounts

TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"  # the ``time`` column: UTC to the second

COLUMNS = (
    "time",
    "change",
    "source",
    "commit",
    "tree_changes",
    "area",
    "files",
    "functions",
    "lines",
    "code",
    "logical",
    "comments",
    "multiline_strings",
    "blank",
    "cc_mean",
    "cc_max",
    "mi_mean",
    "mi_min",
    "statements",
    "statements_covered",
    "branches",
    "branches_covered",
    "branch_percent",
    "python",
    "radon",
    "coverage",
)

# The columns that are not text: whole numbers, then numbers that may be empty, with the
# decimals they are written with.
_INTS = ("files", "functions", "lines", "code", "logical", "comments", "multiline_strings", "blank")
_OPTIONAL_INTS = (
    "cc_max",
    "statements",
    "statements_covered",
    "branches",
    "branches_covered",
)
_DECIMALS = {"cc_mean": 2, "mi_mean": 2, "mi_min": 2, "branch_percent": 1}


@dataclass(frozen=True)
class RunStamp:
    """What the rows of one run share."""

    time: str
    change: str
    source: str
    commit: str
    tree_changes: str
    python: str
    radon: str
    coverage: str


@dataclass(frozen=True)
class MetricsRow:
    """One area at one run: the columns of the record, in order."""

    time: str
    change: str
    source: str
    commit: str
    tree_changes: str
    area: str
    files: int
    functions: int
    lines: int
    code: int
    logical: int
    comments: int
    multiline_strings: int
    blank: int
    cc_mean: float | None
    cc_max: int | None
    mi_mean: float | None
    mi_min: float | None
    statements: int | None
    statements_covered: int | None
    branches: int | None
    branches_covered: int | None
    branch_percent: float | None
    python: str
    radon: str
    coverage: str


def make_row(
    stamp: RunStamp, area: str, figures: AreaFigures, counts: CoverageCounts | None
) -> MetricsRow:
    """Join a run's stamp, an area's figures and its coverage counts (None: not measured)."""
    if counts is None:
        coverage_cells: dict[str, object] = dict.fromkeys(
            ("statements", "statements_covered", "branches", "branches_covered", "branch_percent")
        )
    else:
        percent = counts.branches_covered / counts.branches * 100 if counts.branches else 100.0
        coverage_cells = {**asdict(counts), "branch_percent": round(percent, 1)}
    stamp_cells = asdict(stamp)
    stamp_cells["coverage"] = stamp.coverage if counts is not None else ""
    return MetricsRow(area=area, **stamp_cells, **asdict(figures), **coverage_cells)  # type: ignore[arg-type]  # the three dicts hold exactly the columns, checked by the tests


def _number(kind: Callable[[str], float], name: str, text: str) -> float:
    """Read ``text`` with ``kind`` (``int`` or ``float``); a bad cell names its column."""
    try:
        return kind(text)
    except ValueError:
        raise ValueError(f"column {name}: '{text}' is not a number") from None


def _to_row(cells: csvfile.Row) -> MetricsRow:
    values: dict[str, object] = {}
    for name in COLUMNS:
        text = cells[name]
        if name in _DECIMALS:
            values[name] = _number(float, name, text) if text else None
        elif name in _OPTIONAL_INTS:
            values[name] = _number(int, name, text) if text else None
        elif name in _INTS:
            values[name] = _number(int, name, text)
        else:
            values[name] = text
    return MetricsRow(**values)  # type: ignore[arg-type]  # the names are the columns, checked by the tests


def _to_cells(row: MetricsRow) -> csvfile.Row:
    cells: csvfile.Row = {}
    for name, value in asdict(row).items():
        if value is None:
            cells[name] = ""
        elif name in _DECIMALS:
            cells[name] = f"{value:.{_DECIMALS[name]}f}"
        else:
            cells[name] = str(value)
    return cells


def read_rows(path: Path, shown: str | None = None) -> list[MetricsRow]:
    """Read the record; a missing file has no rows.

    ``shown`` is how an error names the file (default: ``path`` as given).

    Raises:
        OSError: the file cannot be read.
        ValueError: the header is wrong, a row has the wrong number of fields, or a cell is
            not the number its column holds.
    """
    rows = []
    for number, cells in enumerate(csvfile.read_rows(path, list(COLUMNS)), start=1):
        try:
            rows.append(_to_row(cells))
        except ValueError as error:
            raise ValueError(f"{shown or path}: data row {number}, {error}") from None
    return rows


def write_rows(path: Path, rows: Sequence[MetricsRow]) -> None:
    """Write the header and the rows, replacing the file whole."""
    csvfile.write_rows(path, list(COLUMNS), [_to_cells(row) for row in rows])
