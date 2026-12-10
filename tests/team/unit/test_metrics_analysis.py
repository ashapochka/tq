"""The chart data of the code metrics record (ADR-44, design D7).

The data are read from ``tests/team/fixtures/team-records/code-metrics.csv`` through
``records.load`` and ``TEAM_RECORDS``, as the notebook reads the real record: four runs
(``alpha`` a backfill run with empty coverage cells and no ``scripts`` row, then ``beta``,
``gamma`` and ``delta``) of the areas ``src``, ``tests`` and ``scripts``.
"""

from pathlib import Path

import pytest

from team_lib import csvfile, metrics_analysis, metrics_record, records

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "team-records"
CHANGES = ["alpha", "beta", "gamma", "delta"]
RUNS = len(CHANGES)


@pytest.fixture
def rows(monkeypatch: pytest.MonkeyPatch) -> list[csvfile.Row]:
    monkeypatch.setenv("TEAM_RECORDS", str(FIXTURES))
    return records.load("code-metrics.csv")


def panel_with(
    panels: list[tuple[str, str, list[tuple[str, str, bool, list[float | None]]]]], word: str
) -> list[tuple[str, str, bool, list[float | None]]]:
    (found,) = [lines for title, _, lines in panels if word in title.lower()]
    return found


def run_row(time: str, change: str) -> csvfile.Row:
    return {"time": time, "change": change, "area": "src"}


# --- the fixture -----------------------------------------------------------------------------


def test_the_fixture_header_is_the_one_of_the_record() -> None:
    first_line = (FIXTURES / "code-metrics.csv").read_text(encoding="utf-8").splitlines()[0]

    assert first_line.split(",") == list(metrics_record.COLUMNS)
    assert len(metrics_record.read_rows(FIXTURES / "code-metrics.csv")) == 11


# --- run_labels ------------------------------------------------------------------------------


def test_run_labels_gives_the_change_of_each_run_in_time_order(rows: list[csvfile.Row]) -> None:
    assert metrics_analysis.run_labels(rows) == CHANGES


def test_run_labels_puts_the_runs_in_time_order_whatever_the_order_of_the_rows(
    rows: list[csvfile.Row],
) -> None:
    assert metrics_analysis.run_labels(list(reversed(rows))) == CHANGES


def test_a_run_is_one_time_and_change_so_two_changes_at_one_time_are_two_runs() -> None:
    rows = [
        run_row("2026-11-01T00:00:00Z", "one"),
        run_row("2026-11-01T00:00:00Z", "one"),
        run_row("2026-11-01T00:00:00Z", "two"),
    ]

    assert metrics_analysis.run_labels(rows) == ["one", "two"]


def test_a_change_name_seen_in_two_runs_labels_both() -> None:
    rows = [run_row("2026-11-01T00:00:00Z", "adhoc"), run_row("2026-11-02T00:00:00Z", "adhoc")]

    assert metrics_analysis.run_labels(rows) == ["adhoc", "adhoc"]


def test_run_labels_of_no_rows_is_empty() -> None:
    assert metrics_analysis.run_labels([]) == []


# --- code_metric_panels ----------------------------------------------------------------------


def test_every_line_has_one_value_per_run(rows: list[csvfile.Row]) -> None:
    panels = metrics_analysis.code_metric_panels(rows)

    assert panels
    for _, _, lines in panels:
        assert lines
        assert all(len(values) == RUNS for _, _, _, values in lines)


def test_the_first_panel_charts_the_code_lines_with_a_line_per_area(
    rows: list[csvfile.Row],
) -> None:
    (title, unit, lines) = metrics_analysis.code_metric_panels(rows)[0]

    assert title == "Code lines (thousands)"
    assert unit == "thousand lines"
    assert lines == [
        ("src", "src", False, [0.1, 0.12, 0.13, 0.15]),
        ("tests", "tests", False, [0.04, 0.045, 0.05, 0.06]),
        ("scripts", "scripts", False, [None, 0.02, 0.022, 0.025]),
    ]


def test_the_panels_of_no_rows_keep_their_places_and_titles_with_no_line() -> None:
    # Guard: passes today apart from the first title, which the test above pins.
    panels = metrics_analysis.code_metric_panels([])

    assert [title for title, _, _ in panels][1:] == [
        "Cyclomatic complexity (cc) per function",
        "Maintainability index (mean per file)",
        "Coverage: statements and branches measured",
    ]
    assert len(panels) == 4
    assert all(lines == [] for _, _, lines in panels)


def test_a_complexity_panel_leaves_none_for_an_area_with_no_function(
    rows: list[csvfile.Row],
) -> None:
    lines = panel_with(metrics_analysis.code_metric_panels(rows), "cc")

    assert [None] * RUNS in [values for _, _, _, values in lines]


def test_the_statements_panel_holds_only_the_areas_with_coverage_cells(
    rows: list[csvfile.Row],
) -> None:
    lines = panel_with(metrics_analysis.code_metric_panels(rows), "statements")

    assert {group for _, group, _, _ in lines} == {"src", "scripts"}


def test_the_statements_panel_has_a_gap_for_the_backfill_run(rows: list[csvfile.Row]) -> None:
    lines = panel_with(metrics_analysis.code_metric_panels(rows), "statements")

    assert all(values[0] is None for _, _, _, values in lines)
    assert all(values[1] is not None for _, _, _, values in lines)


def test_the_area_is_the_group_of_its_lines_and_only_max_and_branches_are_dashed(
    rows: list[csvfile.Row],
) -> None:
    panels = metrics_analysis.code_metric_panels(rows)

    complexity = panel_with(panels, "cc")
    coverage = panel_with(panels, "statements")
    assert [(label, group, dashed) for label, group, dashed, _ in complexity] == [
        ("src mean", "src", False),
        ("src max", "src", True),
        ("tests mean", "tests", False),
        ("tests max", "tests", True),
        ("scripts mean", "scripts", False),
        ("scripts max", "scripts", True),
    ]
    assert [(label, group, dashed) for label, group, dashed, _ in coverage] == [
        ("src statements", "src", False),
        ("src branches", "src", True),
        ("scripts statements", "scripts", False),
        ("scripts branches", "scripts", True),
    ]
