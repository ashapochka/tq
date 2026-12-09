"""Tests of the KPI record reader: targets, time boxes and the work plan's estimate (D1)."""

import re
from pathlib import Path

import pytest

from team_lib import kpi_records
from team_lib.kpi_records import PlanEstimate, Target

KPI_HEAD = "| Key | KPI | Measure | Unit | Target | Grounded on | Owner |"
AGENT_HEAD = "| Key | KPI | Measure | Unit | Target | Roles |"
BOX_HEAD = "| Role | Minutes |"
PLAN_HEAD = "| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |"
EN_DASH = chr(0x2013)


def exactly(message: str) -> str:
    """A ``match`` pattern that accepts only this whole message."""
    return f"^{re.escape(message)}$"


def kpi_file(tmp_path: Path, *rows: str, intro: str = "Intro.\n") -> Path:
    """Write a record with the KPI table made of ``rows`` and a valid time-box table."""
    lines = [intro, "## KPIs", "", KPI_HEAD, "|---|---|---|---|---|---|---|", *rows]
    lines += ["", "## Time boxes", "", BOX_HEAD, "|---|---|", "| test-engineer | 10 |"]
    lines += ["| other | 20 |", "", "Closing text.", ""]
    path = tmp_path / "kpis.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def box_file(tmp_path: Path, *rows: str, header: bool = True) -> Path:
    lines = ["## Time boxes", ""]
    if header:
        lines += [BOX_HEAD, "|---|---|"]
    lines += [*rows, "", "| after | 5 |", ""]
    path = tmp_path / "boxes.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def plan_file(tmp_path: Path, *lines: str) -> Path:
    path = tmp_path / "PLAN.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def plan_row(change: str, cost: str, minutes: str) -> str:
    return f"| 1 | {change} | B-1 | planned | medium | {cost} | {minutes} | text |"


# --- the constants ---------------------------------------------------------------


def test_the_headers_keys_and_units_are_those_of_the_record() -> None:
    assert kpi_records.KPI_HEADER == [
        "Key",
        "KPI",
        "Measure",
        "Unit",
        "Target",
        "Grounded on",
        "Owner",
    ]
    assert kpi_records.AGENT_HEADER == ["Key", "KPI", "Measure", "Unit", "Target", "Roles"]
    assert kpi_records.AGENT_KEYS == (
        "findings-kept",
        "runs-per-group",
        "role-overruns",
        "cost-per-run",
    )
    assert kpi_records.BOX_HEADER == ["Role", "Minutes"]
    assert kpi_records.KEYS == (
        "turnaround",
        "cost",
        "escapes",
        "qa-pack",
        "qa-engineer",
        "lead-share-team",
        "lead-share-other",
        "overruns",
    )
    assert kpi_records.UNITS == ("%", "s", "min", "defects", "$", "runs")


# --- read_targets ----------------------------------------------------------------


def test_read_targets_returns_the_rows_in_order_with_bounds_and_trends(tmp_path: Path) -> None:
    path = kpi_file(
        tmp_path,
        "| turnaround | Turnaround | changes in time | % | >= 80 | QS-09 | Lead |",
        "| qa-pack | QA pack time | median | s | <= 150 | QS-11 | qa-engineer |",
        "| qa-engineer | QA engineer time | longest | min | <= 20.5 | QS-11 | qa-engineer |",
        "| lead-share-team | Lead's share of cost, team | share | % | <= 70 | none yet | Lead |",
        "| lead-share-other | Lead's share of cost, other | share | % | - | none yet | Lead |",
        "| escapes | Escaped defects | count | defects | <= 0 | rules | every agent |",
    )
    assert kpi_records.read_targets(path) == [
        Target("turnaround", "Turnaround", "%", ">=", 80.0, "Lead"),
        Target("qa-pack", "QA pack time", "s", "<=", 150.0, "qa-engineer"),
        Target("qa-engineer", "QA engineer time", "min", "<=", 20.5, "qa-engineer"),
        Target("lead-share-team", "Lead's share of cost, team", "%", "<=", 70.0, "Lead"),
        Target("lead-share-other", "Lead's share of cost, other", "%", None, None, "Lead"),
        Target("escapes", "Escaped defects", "defects", "<=", 0.0, "every agent"),
    ]


def test_read_targets_stops_at_the_first_line_that_is_not_a_row(tmp_path: Path) -> None:
    path = kpi_file(tmp_path, "| cost | Cost per change | share | % | >= 90 | QS-10 | Lead |")
    assert [t.key for t in kpi_records.read_targets(path)] == ["cost"]


def test_read_targets_of_an_empty_table_is_empty(tmp_path: Path) -> None:
    assert kpi_records.read_targets(kpi_file(tmp_path)) == []


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        ("| cost | Cost | m | % | >= 90 |", "5 cells, expected 7"),
        ("| cost | Cost | m | % | >= 90 | x |", "6 cells, expected 7"),
        ("| speed | Speed | m | % | >= 90 | x | L |", "unknown KPI key 'speed'"),
        ("| cost | Cost | m | kg | >= 90 | x | L |", "unknown unit 'kg'"),
        ("| cost | Cost | m | % | 90 | x | L |", "'90' is not '-' or a bound such as '<= 150'"),
        ("| cost | Cost | m | % | >=90 | x | L |", "'>=90' is not '-' or a bound such as '<= 150'"),
        ("| cost | Cost | m | % | < 90 | x | L |", "'< 90' is not '-' or a bound such as '<= 150'"),
        (
            "| cost | Cost | m | % | >= nine | x | L |",
            "'>= nine' is not '-' or a bound such as '<= 150'",
        ),
    ],
)
def test_read_targets_refuses_a_bad_row_with_its_line_and_reason(
    tmp_path: Path, row: str, reason: str
) -> None:
    path = kpi_file(tmp_path, "| cost | Cost | m | % | >= 90 | x | Lead |", row)
    # the intro is one line, then: "", heading, "", header, separator, good row, bad row
    bad_line = 8
    with pytest.raises(ValueError, match=exactly(f"{path}: line {bad_line}: {reason}")):
        kpi_records.read_targets(path)


def test_read_targets_without_the_table_says_so(tmp_path: Path) -> None:
    path = tmp_path / "kpis.md"
    path.write_text(
        "# Nothing\n\n| Role | Minutes |\n|---|---|\n| other | 20 |\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match=exactly(f"{path}: no KPI table")):
        kpi_records.read_targets(path)


def test_read_targets_of_a_missing_file_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError, match=r"gone\.md"):
        kpi_records.read_targets(tmp_path / "gone.md")


# --- read_agent_kpis -------------------------------------------------------------


def agent_file(tmp_path: Path, *rows: str) -> Path:
    """Write a record whose Agent KPIs table has these rows; the table's header is line 5."""
    lines = ["# Agent", "", "## Agent KPIs", "", AGENT_HEAD, "|---|---|---|---|---|---|", *rows]
    path = tmp_path / "kpis.md"
    path.write_text("\n".join([*lines, "", "Closing text.", ""]), encoding="utf-8")
    return path


ROW_KEYS = ("findings-kept", "runs-per-group", "role-overruns", "cost-per-run")
ROWS = [
    "| findings-kept | F | m | % | - | code-reviewer |",
    "| runs-per-group | R | m | runs | - | test-engineer |",
    "| role-overruns | O | m | % | - | every role |",
    "| cost-per-run | C | m | $ | - | every role |",
]


def test_read_agent_kpis_returns_the_rows_in_order_with_roles_as_owner(tmp_path: Path) -> None:
    path = agent_file(
        tmp_path,
        "| findings-kept | Findings kept | share | % | - | code-reviewer, qa-engineer |",
        "| runs-per-group | Runs per task group | runs | runs | <= 2 | test-engineer |",
        "| role-overruns | Role overruns | share | % | >= 5.5 | every role |",
        "| cost-per-run | Cost per run | median | $ | - | every role |",
    )
    assert kpi_records.read_agent_kpis(path) == [
        Target("findings-kept", "Findings kept", "%", None, None, "code-reviewer, qa-engineer"),
        Target("runs-per-group", "Runs per task group", "runs", "<=", 2.0, "test-engineer"),
        Target("role-overruns", "Role overruns", "%", ">=", 5.5, "every role"),
        Target("cost-per-run", "Cost per run", "$", None, None, "every role"),
    ]


def test_read_agent_kpis_stops_at_the_first_line_that_is_not_a_row(tmp_path: Path) -> None:
    path = agent_file(tmp_path, *ROWS)
    assert [t.key for t in kpi_records.read_agent_kpis(path)] == list(ROW_KEYS)


def test_read_agent_kpis_of_an_empty_table_names_the_first_missing_key(tmp_path: Path) -> None:
    path = agent_file(tmp_path)
    with pytest.raises(ValueError, match=exactly(f"{path}: no agent KPI 'findings-kept'")):
        kpi_records.read_agent_kpis(path)


@pytest.mark.parametrize("key", ROW_KEYS)
def test_read_agent_kpis_without_one_of_the_four_keys_names_it(tmp_path: Path, key: str) -> None:
    rows = [row for row in ROWS if not row.startswith(f"| {key} ")]
    assert len(rows) == 3
    path = agent_file(tmp_path, *rows)
    with pytest.raises(ValueError, match=exactly(f"{path}: no agent KPI '{key}'")):
        kpi_records.read_agent_kpis(path)


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        pytest.param("| cost-per-run | C | m | $ | - |", "5 cells, expected 6", id="short"),
        pytest.param(
            "| cost-per-run | C | m | $ | - | every role | x |", "7 cells, expected 6", id="long"
        ),
        pytest.param(
            "| turnaround | C | m | % | - | every role |",
            "unknown agent KPI key 'turnaround'",
            id="a key of the other table",
        ),
        pytest.param("| cost-per-run | C | m | kg | - | r |", "unknown unit 'kg'", id="unit"),
        pytest.param(
            "| cost-per-run | C | m | $ | 5 | r |",
            "'5' is not '-' or a bound such as '<= 150'",
            id="bound",
        ),
    ],
)
def test_read_agent_kpis_refuses_a_bad_row_with_its_line_and_reason(
    tmp_path: Path, row: str, reason: str
) -> None:
    path = agent_file(tmp_path, "| findings-kept | F | m | % | - | code-reviewer |", row)
    with pytest.raises(ValueError, match=exactly(f"{path}: line 8: {reason}")):
        kpi_records.read_agent_kpis(path)


def test_read_agent_kpis_without_the_table_says_so(tmp_path: Path) -> None:
    path = kpi_file(tmp_path, "| cost | Cost | m | % | >= 90 | x | Lead |")
    with pytest.raises(ValueError, match=exactly(f"{path}: no agent KPI table")):
        kpi_records.read_agent_kpis(path)


def test_read_agent_kpis_of_a_missing_file_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError, match=r"gone\.md"):
        kpi_records.read_agent_kpis(tmp_path / "gone.md")


def test_the_target_owner_defaults_to_empty() -> None:
    assert Target("k", "K", "%", None, None).owner == ""


# --- read_time_boxes -------------------------------------------------------------


def test_read_time_boxes_maps_each_role_to_its_minutes(tmp_path: Path) -> None:
    path = box_file(tmp_path, "| test-engineer | 10 |", "| code-reviewer | 15 |", "| other | 20 |")
    assert kpi_records.read_time_boxes(path) == {
        "test-engineer": 10,
        "code-reviewer": 15,
        "other": 20,
    }


def test_read_time_boxes_reads_the_table_of_a_full_record(tmp_path: Path) -> None:
    path = kpi_file(tmp_path, "| cost | Cost | m | % | >= 90 | x |")
    assert kpi_records.read_time_boxes(path) == {"test-engineer": 10, "other": 20}


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        ("| devops-engineer |", "1 cells, expected 2"),
        ("| devops-engineer | 10 | x |", "3 cells, expected 2"),
        ("| devops-engineer | ten |", "'ten' is not a whole number of minutes"),
        ("| devops-engineer | 7.5 |", "'7.5' is not a whole number of minutes"),
    ],
)
def test_read_time_boxes_refuses_a_bad_row_with_its_line_and_reason(
    tmp_path: Path, row: str, reason: str
) -> None:
    path = box_file(tmp_path, "| other | 20 |", row)
    with pytest.raises(ValueError, match=exactly(f"{path}: line 6: {reason}")):
        kpi_records.read_time_boxes(path)


def test_read_time_boxes_without_the_table_says_so(tmp_path: Path) -> None:
    path = box_file(tmp_path, header=False)
    with pytest.raises(ValueError, match=exactly(f"{path}: no time-box table")):
        kpi_records.read_time_boxes(path)


def test_read_time_boxes_without_an_other_row_says_so(tmp_path: Path) -> None:
    path = box_file(tmp_path, "| test-engineer | 10 |")
    with pytest.raises(ValueError, match=exactly(f"{path}: the time-box table has no 'other' row")):
        kpi_records.read_time_boxes(path)


def test_read_time_boxes_of_a_missing_file_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError, match=r"gone\.md"):
        kpi_records.read_time_boxes(tmp_path / "gone.md")


# --- plan_estimate ---------------------------------------------------------------


def test_plan_estimate_reads_the_ranges_of_the_changes_row(tmp_path: Path) -> None:
    path = plan_file(
        tmp_path,
        PLAN_HEAD,
        "|---|---|---|---|---|---|---|---|",
        plan_row("other-change", "1-2", "3-4"),
        plan_row("add-x", "7.5-14", "20-45"),
    )
    assert kpi_records.plan_estimate(path, "add-x") == PlanEstimate(7.5, 14.0, 20, 45)


def test_plan_estimate_accepts_an_en_dash(tmp_path: Path) -> None:
    path = plan_file(
        tmp_path,
        PLAN_HEAD,
        "|---|---|---|---|---|---|---|---|",
        plan_row("add-x", f"10{EN_DASH}23", f"45{EN_DASH}90"),
    )
    assert kpi_records.plan_estimate(path, "add-x") == PlanEstimate(10.0, 23.0, 45, 90)


def test_plan_estimate_finds_the_row_in_the_second_table_and_skips_tables_without_the_columns(
    tmp_path: Path,
) -> None:
    path = plan_file(
        tmp_path,
        "| Change | Closed | Commit | Items |",
        "|---|---|---|---|",
        "| add-x | 2026-12-01 | abc | B-1 |",
        "",
        "Some text.",
        "",
        PLAN_HEAD,
        "|---|---|---|---|---|---|---|---|",
        plan_row("first", "1-2", "3-4"),
        "",
        "| Change | Cost USD | Time min |",
        "|---|---|---|",
        "| add-x | 18-34 | 45-95 |",
    )
    assert kpi_records.plan_estimate(path, "add-x") == PlanEstimate(18.0, 34.0, 45, 95)


def test_plan_estimate_returns_the_first_row_of_a_change(tmp_path: Path) -> None:
    path = plan_file(
        tmp_path,
        PLAN_HEAD,
        "|---|---|---|---|---|---|---|---|",
        plan_row("add-x", "1-2", "3-4"),
        plan_row("add-x", "5-6", "7-8"),
    )
    assert kpi_records.plan_estimate(path, "add-x") == PlanEstimate(1.0, 2.0, 3, 4)


def test_plan_estimate_of_a_change_without_a_row_is_none(tmp_path: Path) -> None:
    path = plan_file(
        tmp_path, PLAN_HEAD, "|---|---|---|---|---|---|---|---|", plan_row("a", "1-2", "3-4")
    )
    assert kpi_records.plan_estimate(path, "add-x") is None


def test_plan_estimate_of_a_plan_without_a_table_is_none(tmp_path: Path) -> None:
    assert kpi_records.plan_estimate(plan_file(tmp_path, "# Plan", "", "text"), "add-x") is None


@pytest.mark.parametrize(
    ("cost", "minutes", "cell", "column_line"),
    [
        ("10", "45-90", "10", 3),
        ("10-23", "-", "-", 3),
        ("a-b", "45-90", "a-b", 3),
        ("10-23", "45-", "45-", 3),
    ],
)
def test_plan_estimate_refuses_a_value_that_is_not_a_range(
    tmp_path: Path, cost: str, minutes: str, cell: str, column_line: int
) -> None:
    path = plan_file(
        tmp_path, PLAN_HEAD, "|---|---|---|---|---|---|---|---|", plan_row("add-x", cost, minutes)
    )
    message = f"{path}: line {column_line}: '{cell}' is not a range"
    with pytest.raises(ValueError, match=exactly(message)):
        kpi_records.plan_estimate(path, "add-x")


KIND_HEAD = "| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |"
KIND_SEP = "|---|---|---|---|---|---|---|---|---|"


def kind_row(kind: str) -> str:
    return f"| 1 | add-x | B-1 | planned | medium | {kind} | 7-14 | 20-45 | text |"


@pytest.mark.parametrize(
    ("cell", "kind"),
    [
        ("team", "team"),
        ("other", "other"),
        ("-", None),
        (EN_DASH, None),
        ("", None),
    ],
)
def test_plan_estimate_reads_the_kind_column(tmp_path: Path, cell: str, kind: str | None) -> None:
    path = plan_file(tmp_path, KIND_HEAD, KIND_SEP, kind_row(cell))
    assert kpi_records.plan_estimate(path, "add-x") == PlanEstimate(7.0, 14.0, 20, 45, kind)


def test_plan_estimate_without_a_kind_column_gives_no_kind(tmp_path: Path) -> None:
    path = plan_file(
        tmp_path, PLAN_HEAD, "|---|---|---|---|---|---|---|---|", plan_row("add-x", "1-2", "3-4")
    )
    assert kpi_records.plan_estimate(path, "add-x") == PlanEstimate(1.0, 2.0, 3, 4, None)


def test_plan_estimate_refuses_a_kind_that_is_not_team_or_other(tmp_path: Path) -> None:
    path = plan_file(tmp_path, KIND_HEAD, KIND_SEP, kind_row("both"))
    message = f"{path}: line 3: 'both' is not team, other or a dash"
    with pytest.raises(ValueError, match=exactly(message)):
        kpi_records.plan_estimate(path, "add-x")


def test_plan_estimate_of_a_missing_file_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError, match=r"gone\.md"):
        kpi_records.plan_estimate(tmp_path / "gone.md", "add-x")
