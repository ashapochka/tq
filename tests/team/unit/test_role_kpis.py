"""Tests of the per-role KPIs: the review counts, the measures and the table (D3, D4).

Choices where the design leaves a detail open, each pinned here:

- ``reviews`` is keyed by change name; the checker of a row is the text of its Agent cell
  before the first ``,`` or `` (``.
- A checker is a role that appears in ``reviews`` for a change of the window.
- A cell of ``role_table`` that has no value is ``-``; the ``Runs`` cell is a plain count.
- The table is the heading line, an empty line, the header line, a separator, one row per role
  with a run in the window, in the order of ``boxes`` (the time boxes are in the roster's order),
  an empty line and the legend.
"""

import re
from pathlib import Path

import pytest

from team_lib import review_counts, role_kpis
from team_lib.estimates import Estimate
from team_lib.kpi_measure import Records, show
from team_lib.kpi_records import Target

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "team-records"
BOXES = {"test-engineer": 10, "code-reviewer": 10, "other": 20}
MARKS = (
    "✓ met, ✗ not met, - does not apply to the role (its Roles cell in the KPI record) "
    "or no data; trend: no target yet."
)
TREND_MARKS = "`-` does not apply to the role (its Roles cell in the KPI record) or no data."
TAIL = (
    "Rows follow the KPI record's time-box table, then the other roles by name; "
    "a role with no run in the window is left out; overruns count against the role's "
    "time box, or `other`'s for a role the KPI record does not list."
)
LEGEND = f"{MARKS} {TAIL}"
TREND_LEGEND = f"{TREND_MARKS} {TAIL}"
KEYS = ["findings-kept", "runs-per-group", "role-overruns", "cost-per-run"]
HEADER = "| Role | Runs | Findings kept | Runs per group | Role overruns | Cost per run |"


def est(change: str) -> Estimate:
    return Estimate(
        change=change,
        archived="2026-12-01",
        size=None,
        groups=None,
        files=None,
        cost_low=None,
        cost_high=None,
        cost=None,
        minutes_low=None,
        minutes_high=None,
        minutes=None,
        kind=None,
    )


def ledger_row(change: str, agent: str, cost: str) -> dict[str, str]:
    return {"run_id": "r", "date": "2026-12-01", "change": change, "agent": agent, "cost_usd": cost}


def time_row(change: str, agent: str, minutes: str, run_id: str = "r") -> dict[str, str]:
    return {"run_id": run_id, "change": change, "agent": agent, "minutes": minutes}


def work_row(run_id: str, change: str, agent: str, tasks: str) -> dict[str, str]:
    return {
        "run_id": run_id,
        "date": "2026-12-01",
        "change": change,
        "agent": agent,
        "backlog": "",
        "tasks": tasks,
        "findings": "",
        "files": "",
        "record": "yes",
    }


def records(
    runs: list[dict[str, str]],
    times: list[dict[str, str]],
    work: list[dict[str, str]] | None = None,
) -> Records:
    return Records([], runs, times, [], [], work or [])


def group_runs(
    runs: list[tuple[str, str, str]],
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Build the run times and work rows of one role from (run id, change, tasks) triples."""
    times = [time_row(change, "test-engineer", "5", run_id) for run_id, change, _ in runs]
    work = [work_row(run_id, change, "test-engineer", tasks) for run_id, change, tasks in runs]
    return times, work


def trend(key: str, unit: str, owner: str = "every role") -> Target:
    return Target(key, key, unit, None, None, owner)


TARGETS = [
    Target("findings-kept", "Findings kept", "%", ">=", 70.0, "code-reviewer, qa-engineer"),
    trend("runs-per-group", "runs", "test-engineer, software-engineer"),
    Target("role-overruns", "Role overruns", "%", "<=", 10.0, "every role"),
    trend("cost-per-run", "$", "every role"),
]


# --- findings_counts -------------------------------------------------------------


def test_findings_counts_reads_the_reviews_table_of_an_acceptance_record() -> None:
    text = (FIXTURES / "acceptance.md").read_text(encoding="utf-8")
    assert review_counts.findings_counts(text) == [
        ("code-reviewer", 4, 1),
        ("code-reviewer", 2, 1),
        ("qa-engineer", 0, 0),
        ("prompt", 3, 0),
        ("prompt-auditor", 2, 0),
        ("solution-architect", 1, 1),
        ("code-reviewer", 5, 2),
    ]


def acceptance_file(archive: Path, text: str) -> Path:
    """Write the acceptance record of change ``x`` (archived 2026-12-01) into ``archive``."""
    folder = archive / "2026-12-01-x"
    folder.mkdir()
    file = folder / "acceptance.md"
    file.write_text(text, encoding="utf-8")
    return file


REVIEWS_HEAD = "| Agent | Model / effort | Findings | Dismissed |\n|---|---|---|---|\n"


@pytest.mark.parametrize(
    ("cell", "checker"),
    [
        pytest.param("prompt-auditor round 1", "prompt-auditor", id="a round"),
        pytest.param("solution-architect decide (1 run)", "solution-architect", id="a count"),
        pytest.param("code-reviewer, area review A", "code-reviewer", id="a comma"),
        pytest.param("code-reviewer", "code-reviewer", id="the bare name"),
        pytest.param("qa-engineer2 pass", "qa-engineer2", id="a digit in the name"),
    ],
)
def test_the_checker_is_the_leading_role_name_of_the_agent_cell(cell: str, checker: str) -> None:
    text = f"## Reviews\n\n{REVIEWS_HEAD}| {cell} | opus | 3 | 1 |\n"
    assert review_counts.findings_counts(text) == [(checker, 3, 1)]


@pytest.mark.parametrize("column", ["Findings", "Dismissed"])
def test_a_reviews_table_without_a_counted_column_is_refused_naming_the_column(
    tmp_path: Path, column: str
) -> None:
    head = REVIEWS_HEAD.replace(column, "Other")
    text = f"## Reviews\n\n{head}| code-reviewer | opus | 3 | 1 |\n"
    file = acceptance_file(tmp_path, text)
    message = f"{file}: the Reviews table has no '{column}' column"
    with pytest.raises(ValueError, match=re.escape(message)):
        review_counts.read_reviews(tmp_path, [est("x")])


def test_a_reviews_row_with_fewer_cells_than_its_header_is_refused(tmp_path: Path) -> None:
    text = f"## Reviews\n\n{REVIEWS_HEAD}| code-reviewer | opus |\n"
    file = acceptance_file(tmp_path, text)
    message = f"{file}: a Reviews row has fewer cells than its header"
    with pytest.raises(ValueError, match=re.escape(message)):
        review_counts.read_reviews(tmp_path, [est("x")])


def test_a_change_without_an_acceptance_record_is_skipped_and_the_next_is_read(
    tmp_path: Path,
) -> None:
    acceptance_file(tmp_path, f"## Reviews\n\n{REVIEWS_HEAD}| code-reviewer | opus | 3 | 1 |\n")
    assert review_counts.read_reviews(tmp_path, [est("missing"), est("x")]) == {
        "x": [("code-reviewer", 3, 1)]
    }


def test_findings_counts_of_a_record_without_a_reviews_table_is_empty() -> None:
    assert (
        review_counts.findings_counts("# Acceptance\n\n## Summary\n\n| a | b |\n|---|---|\n") == []
    )


# --- role_measures ---------------------------------------------------------------

CHANGES = [est("a"), est("b")]


def measures(
    runs: list[dict[str, str]],
    times: list[dict[str, str]],
    reviews: dict[str, list[tuple[str, int, int]]] | None = None,
) -> dict[str, dict[str, float | None]]:
    return role_kpis.role_measures(records(runs, times), CHANGES, BOXES, reviews or {})


def test_role_measures_has_the_four_keys_for_each_role_with_a_run_in_the_window() -> None:
    times = [
        time_row("a", "test-engineer", "5"),
        time_row("b", "code-reviewer", "5"),
        time_row("z", "qa-engineer", "5"),
    ]
    values = measures([], times)
    assert set(values) == {"test-engineer", "code-reviewer"}
    assert list(values["test-engineer"]) == KEYS


def test_findings_kept_is_the_percent_of_the_findings_not_dismissed_over_the_window() -> None:
    reviews = {
        "a": [("code-reviewer", 4, 1)],
        "b": [("code-reviewer", 2, 0), ("code-reviewer", 0, 0)],
        "z": [("code-reviewer", 100, 100)],
    }
    times = [time_row("a", "code-reviewer", "5"), time_row("a", "test-engineer", "5")]
    values = measures([], times, reviews)
    assert values["code-reviewer"]["findings-kept"] == pytest.approx(500 / 6)
    assert values["test-engineer"]["findings-kept"] is None


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        pytest.param([("code-reviewer", 0, 2)], None, id="no findings and dismissed adds nothing"),
        pytest.param([("code-reviewer", 2, 3)], 0.0, id="dismissed is capped at the findings"),
        pytest.param(
            [("code-reviewer", 0, 2), ("code-reviewer", 4, 1)], 75.0, id="the cap is per row"
        ),
    ],
)
def test_findings_kept_takes_the_dismissed_of_a_row_at_most_up_to_its_findings(
    rows: list[tuple[str, int, int]], expected: float | None
) -> None:
    values = measures([], [time_row("a", "code-reviewer", "5")], {"a": rows})
    assert values["code-reviewer"]["findings-kept"] == expected


def test_findings_kept_of_a_checker_that_raised_none_is_none() -> None:
    reviews = {"a": [("qa-engineer", 0, 0)]}
    values = measures([], [time_row("a", "qa-engineer", "5")], reviews)
    assert values["qa-engineer"]["findings-kept"] is None


def test_role_overruns_is_the_percent_of_runs_over_the_box_the_box_itself_included() -> None:
    times = [time_row("a", "test-engineer", m) for m in ("5", "10", "12", "20")]
    assert measures([], times)["test-engineer"]["role-overruns"] == pytest.approx(50.0)


def test_role_overruns_uses_the_other_box_for_a_role_without_one() -> None:
    times = [time_row("a", "ux-reviewer", m) for m in ("20", "21")]
    assert measures([], times)["ux-reviewer"]["role-overruns"] == pytest.approx(50.0)


def test_role_overruns_counts_the_runs_of_the_window_only() -> None:
    times = [time_row("a", "test-engineer", "5"), time_row("z", "test-engineer", "50")]
    assert measures([], times)["test-engineer"]["role-overruns"] == 0.0


def group_measure(runs: list[tuple[str, str, str]]) -> float | None:
    times, work = group_runs(runs)
    records_ = records([], times, work)
    values = role_kpis.role_measures(records_, CHANGES, BOXES, {})
    return values["test-engineer"]["runs-per-group"]


def test_runs_per_group_takes_the_group_from_the_task_number() -> None:
    runs = [("r1", "a", "1.2"), ("r2", "a", "1.1, 1.3")]
    assert group_measure(runs) == pytest.approx(2.0)


def test_runs_per_group_counts_the_distinct_change_and_group_pairs_across_changes() -> None:
    runs = [("r1", "a", "1.1"), ("r2", "a", "1.2"), ("r3", "b", "1.1"), ("r4", "b", "2.1")]
    assert group_measure(runs) == pytest.approx(4 / 3)


def test_runs_per_group_counts_a_run_without_a_task_in_neither_number() -> None:
    times, work = group_runs([("r1", "a", "1.1"), ("r2", "a", "")])
    times.append(time_row("a", "test-engineer", "5", "r3"))  # no work row at all
    values = role_kpis.role_measures(records([], times, work), CHANGES, BOXES, {})
    assert values["test-engineer"]["runs-per-group"] == pytest.approx(1.0)


def test_runs_per_group_of_a_role_without_tasks_is_none() -> None:
    times, work = group_runs([("r1", "a", "1.1")])
    times.append(time_row("a", "code-reviewer", "5", "c1"))
    work.append(work_row("c1", "a", "code-reviewer", ""))
    values = role_kpis.role_measures(records([], times, work), CHANGES, BOXES, {})
    assert values["test-engineer"]["runs-per-group"] == pytest.approx(1.0)
    assert values["code-reviewer"]["runs-per-group"] is None


def test_runs_per_group_ignores_the_runs_outside_the_window() -> None:
    runs = [("r1", "a", "1.1"), ("r2", "z", "1.1"), ("r3", "z", "1.2")]
    assert group_measure(runs) == pytest.approx(1.0)


def test_cost_per_run_is_the_median_of_the_role_runs_of_the_window() -> None:
    runs = [
        ledger_row("a", "test-engineer", "1.0"),
        ledger_row("b", "test-engineer", "10.0"),
        ledger_row("a", "test-engineer", "3.0"),
        ledger_row("z", "test-engineer", "99.0"),
        ledger_row("a", "code-reviewer", "7.0"),
    ]
    times = [time_row("a", "test-engineer", "5"), time_row("a", "code-reviewer", "5")]
    values = measures(runs, times)
    assert values["test-engineer"]["cost-per-run"] == pytest.approx(3.0)
    assert values["code-reviewer"]["cost-per-run"] == pytest.approx(7.0)


def test_cost_per_run_counts_an_empty_cost_as_zero_and_is_none_without_a_ledger_row() -> None:
    runs = [ledger_row("a", "test-engineer", ""), ledger_row("a", "test-engineer", "4.0")]
    times = [time_row("a", "test-engineer", "5"), time_row("a", "code-reviewer", "5")]
    values = measures(runs, times)
    assert values["test-engineer"]["cost-per-run"] == pytest.approx(2.0)
    assert values["code-reviewer"]["cost-per-run"] is None


# --- role_table ------------------------------------------------------------------


def table_records() -> Records:
    runs = [
        ledger_row("a", "test-engineer", "1.0"),
        ledger_row("b", "test-engineer", "3.0"),
        ledger_row("b", "code-reviewer", "4.0"),
        ledger_row("b", "lead", "50.0"),
    ]
    times = [
        time_row("a", "test-engineer", "5"),
        time_row("b", "test-engineer", "12"),
        time_row("b", "code-reviewer", "4"),
    ]
    return Records(CHANGES, runs, times, [], [])


REVIEWS = {"a": [("code-reviewer", 4, 1)], "b": [("code-reviewer", 2, 0)]}


def test_role_table_has_the_heading_the_header_and_a_row_per_role_in_the_order_of_the_boxes() -> (
    None
):
    lines = role_kpis.role_table(table_records(), TARGETS, BOXES, REVIEWS, 10, 0)
    assert lines[0] == "**Newest window, changes 1-2:** 2 roles with runs."
    assert lines[1] == ""
    assert lines[2] == HEADER
    assert lines[3] == "|---|---:|---:|---:|---:|---:|"
    assert lines[4:-2] == [
        f"| test-engineer | 2 | - | - | **50% ✗** | {show('$', 2.0)} |",
        f"| code-reviewer | 1 | 83% ✓ | - | 0% ✓ | {show('$', 4.0)} |",
    ]


def test_role_table_shows_a_trend_as_the_value_alone() -> None:
    trends = [trend(key, unit) for key, unit in zip(KEYS, ["%", "runs", "%", "$"], strict=True)]
    lines = role_kpis.role_table(table_records(), trends, BOXES, REVIEWS, 10, 0)
    assert lines[4:-2] == [
        f"| test-engineer | 2 | - | - | 50% | {show('$', 2.0)} |",
        f"| code-reviewer | 1 | 83% | - | 0% | {show('$', 4.0)} |",
    ]


def test_role_table_shows_the_runs_per_group_of_a_maker() -> None:
    times, work = group_runs([("r1", "a", "1.1"), ("r2", "a", "1.2"), ("r3", "b", "1.1")])
    team = Records(CHANGES, [], times, [], [], work)
    lines = role_kpis.role_table(team, TARGETS, BOXES, {}, 10, 0)
    assert lines[4:-2] == [f"| test-engineer | 3 | - | {show('runs', 1.5)} | 0% ✓ | - |"]


def test_role_table_shows_a_dash_for_a_kpi_whose_roles_cell_does_not_name_the_role() -> None:
    times, work = group_runs([("r1", "a", "1.1")])
    times.append(time_row("a", "qa-engineer", "5", "q1"))
    work.append(work_row("q1", "a", "qa-engineer", "1.1"))
    targets = [
        trend("findings-kept", "%", "code-reviewer"),
        trend("runs-per-group", "runs", "test-engineer"),
        trend("role-overruns", "%", "every role"),
        trend("cost-per-run", "$", "every role"),
    ]
    lines = role_kpis.role_table(
        Records(CHANGES, [], times, [], [], work), targets, BOXES, {}, 10, 0
    )
    assert f"| test-engineer | 1 | - | {show('runs', 1.0)} | 0% | - |" in lines
    assert "| qa-engineer | 1 | - | - | 0% | - |" in lines


def test_role_table_shows_findings_kept_only_for_the_roles_the_cell_names() -> None:
    targets = [
        trend("findings-kept", "%", "qa-engineer"),
        trend("runs-per-group", "runs"),
        trend("role-overruns", "%"),
        trend("cost-per-run", "$"),
    ]
    lines = role_kpis.role_table(table_records(), targets, BOXES, REVIEWS, 10, 0)
    assert lines[5] == f"| code-reviewer | 1 | - | - | 0% | {show('$', 4.0)} |"


def test_role_table_shows_a_value_for_every_role_when_the_cell_says_every_role() -> None:
    targets = [
        trend("findings-kept", "%"),
        trend("runs-per-group", "runs"),
        trend("role-overruns", "%"),
        trend("cost-per-run", "$"),
    ]
    lines = role_kpis.role_table(table_records(), targets, BOXES, REVIEWS, 10, 0)
    assert lines[5] == f"| code-reviewer | 1 | 83% | - | 0% | {show('$', 4.0)} |"


def test_role_table_puts_the_roles_the_boxes_do_not_list_last_in_alphabetical_order() -> None:
    names = ["zeta", "alpha", "test-engineer", "ux-reviewer", "code-reviewer"]
    times = [time_row("a", name, "5") for name in names]
    lines = role_kpis.role_table(Records(CHANGES, [], times, [], [], []), TARGETS, BOXES, {}, 10, 0)
    rows = [line.split(" | ")[0].removeprefix("| ") for line in lines[4:-2]]
    assert rows == ["test-engineer", "code-reviewer", "alpha", "ux-reviewer", "zeta"]


def test_role_table_back_names_an_older_window_and_its_roles_only() -> None:
    changes = ["c1", "c2", "c3", "c4", "c5"]
    estimates = [est(name) for name in changes]
    times = [time_row("c2", "test-engineer", "5"), time_row("c5", "code-reviewer", "5")]
    team = Records(estimates, [], times, [], [])
    lines = role_kpis.role_table(team, TARGETS, BOXES, {}, 2, 1)
    assert lines[0] == "**Window, changes 2-3:** 1 role with runs."
    assert [line.split(" | ")[0] for line in lines[4:-2]] == ["| test-engineer"]


def test_role_table_says_1_role_for_one_role_in_the_newest_window() -> None:
    times = [time_row("a", "test-engineer", "5")]
    team = Records(CHANGES, [], times, [], [])
    lines = role_kpis.role_table(team, TARGETS, BOXES, {}, 10, 0)
    assert lines[0] == "**Newest window, changes 1-2:** 1 role with runs."


def test_role_table_with_every_kpi_a_trend_says_so_above_and_leads_the_legend_with_the_dash() -> (
    None
):
    trends = [trend(key, unit) for key, unit in zip(KEYS, ["%", "runs", "%", "$"], strict=True)]
    lines = role_kpis.role_table(table_records(), trends, BOXES, REVIEWS, 10, 0)
    assert lines[0] == (
        "**Newest window, changes 1-2:** 2 roles with runs; every KPI is a trend (no target yet)."
    )
    assert lines[-2:] == ["", TREND_LEGEND]


def test_role_table_with_every_kpi_a_trend_says_1_role_for_one_role() -> None:
    trends = [trend(key, unit) for key, unit in zip(KEYS, ["%", "runs", "%", "$"], strict=True)]
    times = [time_row("a", "test-engineer", "5")]
    lines = role_kpis.role_table(Records(CHANGES, [], times, [], []), trends, BOXES, {}, 10, 0)
    assert lines[0] == (
        "**Newest window, changes 1-2:** 1 role with runs; every KPI is a trend (no target yet)."
    )


def test_role_table_ends_with_a_blank_line_and_the_legend() -> None:
    lines = role_kpis.role_table(table_records(), TARGETS, BOXES, REVIEWS, 10, 0)
    assert lines[-2:] == ["", LEGEND]
    assert len(lines) == 8
