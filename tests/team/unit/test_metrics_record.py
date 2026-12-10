"""The code metrics record (ADR-44, design D2): its header, its rows and their text form."""

import re
from dataclasses import replace
from pathlib import Path

import pytest

from team_lib import code_metrics, metrics_coverage, metrics_record

AreaFigures = code_metrics.AreaFigures
CoverageCounts = metrics_coverage.CoverageCounts
COLUMNS = metrics_record.COLUMNS
MetricsRow = metrics_record.MetricsRow
RunStamp = metrics_record.RunStamp
make_row = metrics_record.make_row
read_rows = metrics_record.read_rows
write_rows = metrics_record.write_rows

HEADER = (
    "time,change,source,commit,tree_changes,area,files,functions,lines,code,logical,comments,"
    "multiline_strings,blank,cc_mean,cc_max,mi_mean,mi_min,statements,statements_covered,"
    "branches,branches_covered,branch_percent,python,radon,coverage"
)
STAMP = RunStamp(
    time="2026-12-10T16:05:00Z",
    change="add-code-metrics",
    source="record",
    commit="a" * 40,
    tree_changes="no",
    python="3.13.1",
    radon="6.0.1",
    coverage="7.6.0",
)
FIGURES = AreaFigures(
    files=2,
    functions=3,
    lines=19,
    code=14,
    logical=14,
    comments=1,
    multiline_strings=0,
    blank=4,
    cc_mean=3.0,
    cc_max=4,
    mi_mean=71.5,
    mi_min=60.25,
)
COUNTS = CoverageCounts(statements=14, statements_covered=9, branches=6, branches_covered=4)


def test_the_columns_are_the_header_of_the_design() -> None:
    assert ",".join(COLUMNS) == HEADER
    assert isinstance(COLUMNS, tuple)
    assert len(COLUMNS) == 26


def test_make_row_carries_the_stamp_the_area_and_the_figures() -> None:
    row = make_row(STAMP, "src", FIGURES, COUNTS)

    assert (row.time, row.change, row.source, row.commit, row.tree_changes) == (
        "2026-12-10T16:05:00Z",
        "add-code-metrics",
        "record",
        "a" * 40,
        "no",
    )
    assert (row.area, row.files, row.functions, row.lines, row.code, row.logical) == (
        "src",
        2,
        3,
        19,
        14,
        14,
    )
    assert (row.comments, row.multiline_strings, row.blank) == (1, 0, 4)
    assert (row.cc_mean, row.cc_max, row.mi_mean, row.mi_min) == (3.0, 4, 71.5, 60.25)
    assert (row.python, row.radon, row.coverage) == ("3.13.1", "6.0.1", "7.6.0")


def test_make_row_with_counts_gives_the_branch_percent_with_one_decimal() -> None:
    row = make_row(STAMP, "src", FIGURES, COUNTS)

    assert (row.statements, row.statements_covered) == (14, 9)
    assert (row.branches, row.branches_covered) == (6, 4)
    assert row.branch_percent == 66.7


def test_make_row_of_an_area_without_branches_reads_100_percent() -> None:
    counts = CoverageCounts(statements=3, statements_covered=3, branches=0, branches_covered=0)

    assert make_row(STAMP, "src", FIGURES, counts).branch_percent == 100.0


def test_make_row_without_counts_leaves_the_coverage_cells_and_the_version_empty() -> None:
    row = make_row(STAMP, "tests", FIGURES, None)

    assert row.statements is None
    assert row.statements_covered is None
    assert row.branches is None
    assert row.branches_covered is None
    assert row.branch_percent is None
    assert row.coverage == ""
    assert row.python == "3.13.1"


def written_rows() -> list[MetricsRow]:
    empty = AreaFigures(0, 0, 0, 0, 0, 0, 0, 0, None, None, None, None)
    return [
        make_row(STAMP, "src", FIGURES, COUNTS),
        make_row(replace(STAMP, source="backfill"), "scripts", FIGURES, None),
        make_row(STAMP, "docs", empty, None),
    ]


def test_write_rows_then_read_rows_gives_the_same_rows(tmp_path: Path) -> None:
    path = tmp_path / "code-metrics.csv"
    rows = written_rows()

    write_rows(path, rows)

    assert read_rows(path) == rows


def test_the_file_has_the_header_floats_with_decimals_and_empty_cells_empty(
    tmp_path: Path,
) -> None:
    path = tmp_path / "code-metrics.csv"

    write_rows(path, written_rows())

    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == HEADER
    assert lines[1] == (
        "2026-12-10T16:05:00Z,add-code-metrics,record,"
        + "a" * 40
        + ",no,src,2,3,19,14,14,1,0,4,3.00,4,71.50,60.25,14,9,6,4,66.7,3.13.1,6.0.1,7.6.0"
    )
    assert lines[2].endswith(",3.00,4,71.50,60.25,,,,,,3.13.1,6.0.1,")
    # Four empty figures and five empty coverage cells, then the versions.
    assert lines[3].endswith(",0,0,0" + "," * 10 + "3.13.1,6.0.1,")
    assert len(lines) == 4


def test_write_rows_replaces_the_file_whole(tmp_path: Path) -> None:
    path = tmp_path / "code-metrics.csv"
    write_rows(path, written_rows())

    write_rows(path, written_rows()[:1])

    assert len(read_rows(path)) == 1


def test_read_rows_of_a_missing_file_has_no_rows(tmp_path: Path) -> None:
    assert read_rows(tmp_path / "none.csv") == []


def test_read_rows_of_a_header_alone_has_no_rows(tmp_path: Path) -> None:
    path = tmp_path / "code-metrics.csv"
    path.write_text(HEADER + "\n", encoding="utf-8")

    assert read_rows(path) == []


def test_read_rows_with_a_wrong_header_is_a_value_error(tmp_path: Path) -> None:
    path = tmp_path / "code-metrics.csv"
    path.write_text("time,change\n2026-12-10T16:05:00Z,x\n", encoding="utf-8")

    with pytest.raises(ValueError, match="header"):
        read_rows(path)


@pytest.mark.parametrize(
    ("row", "column", "text"),
    [
        pytest.param(2, "files", "many", id="whole number in the second row"),
        pytest.param(1, "cc_mean", "x.y", id="decimal in the first row"),
    ],
)
def test_read_rows_with_a_cell_that_is_not_a_number_names_the_row_and_the_column(
    tmp_path: Path, row: int, column: str, text: str
) -> None:
    path = tmp_path / "code-metrics.csv"
    write_rows(path, written_rows())
    lines = path.read_text(encoding="utf-8").splitlines()
    cells = lines[row].split(",")
    cells[COLUMNS.index(column)] = text
    lines[row] = ",".join(cells)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    message = f"{path}: data row {row}, column {column}: '{text}' is not a number"
    with pytest.raises(ValueError, match=re.escape(message)):
        read_rows(path)


def test_read_rows_with_a_short_row_is_a_value_error(tmp_path: Path) -> None:
    path = tmp_path / "code-metrics.csv"
    path.write_text(HEADER + "\n2026-12-10T16:05:00Z,x,record\n", encoding="utf-8")

    with pytest.raises(ValueError, match="fields"):
        read_rows(path)
