"""Tests of the KPI library: windows, measures, verdicts, the table and the outliers (D4, D5)."""
# ruff: noqa: RUF001 - the tables spell the multiplication sign for real, not as the letter x

import pytest

from team_lib import estimate_bias, kpis
from team_lib.estimates import Estimate
from team_lib.kpi_records import KEYS, PlanEstimate, Target
from team_lib.kpis import Records

BOXES = {"test-engineer": 10, "devops-engineer": 10, "software-engineer": 10, "other": 20}


def est(
    change: str,
    archived: str = "2026-12-01",
    cost: float | None = None,
    cost_high: float | None = None,
    minutes: int | None = None,
    minutes_high: int | None = None,
    kind: str | None = None,
) -> Estimate:
    return Estimate(
        change=change,
        archived=archived,
        size=None,
        groups=None,
        files=None,
        cost_low=None,
        cost_high=cost_high,
        cost=cost,
        minutes_low=None,
        minutes_high=minutes_high,
        minutes=minutes,
        kind=kind,
    )


def ledger_row(date: str, agent: str, cost: str, change: str = "x") -> dict[str, str]:
    return {"run_id": "r", "date": date, "change": change, "agent": agent, "cost_usd": cost}


def time_row(change: str, agent: str, minutes: str) -> dict[str, str]:
    return {"run_id": "r", "change": change, "agent": agent, "minutes": minutes}


def call_row(change: str, kind: str, seconds: str) -> dict[str, str]:
    return {"call_id": "c", "change": change, "kind": kind, "seconds": seconds}


def defect_row(severity: str, escaped: str) -> dict[str, str]:
    return {"id": "D-14", "severity": severity, "status": "fixed", "escaped": escaped}


def records(
    estimates: list[Estimate] | None = None,
    runs: list[dict[str, str]] | None = None,
    times: list[dict[str, str]] | None = None,
    calls: list[dict[str, str]] | None = None,
    defects: list[dict[str, str]] | None = None,
) -> Records:
    return Records(estimates or [], runs or [], times or [], calls or [], defects or [])


def test_window_numbers_names_one_change_or_a_range() -> None:
    assert kpis.window_numbers(3, 3) == "3"
    assert kpis.window_numbers(1, 8) == "1-8"


# --- windows ---------------------------------------------------------------------


def test_windows_count_back_from_the_last_row_and_the_oldest_may_be_shorter() -> None:
    rows = [est(name) for name in "abcde"]
    assert kpis.windows(rows, 2) == [[rows[0]], [rows[1], rows[2]], [rows[3], rows[4]]]


def test_windows_of_an_exact_multiple_are_all_full() -> None:
    rows = [est(name) for name in "abcd"]
    assert kpis.windows(rows, 2) == [rows[:2], rows[2:]]


def test_windows_of_fewer_rows_than_the_size_is_one_window() -> None:
    rows = [est("a"), est("b")]
    assert kpis.windows(rows, 8) == [rows]


def test_windows_of_no_rows_is_empty() -> None:
    assert kpis.windows([], 8) == []


# --- measure ---------------------------------------------------------------------


def test_measure_has_one_value_per_key() -> None:
    assert set(kpis.measure(records(), [est("a")], BOXES)) == set(KEYS)


def test_measure_of_a_window_without_data_is_none_for_every_key() -> None:
    values = kpis.measure(records(), [est("a")], BOXES)
    assert [key for key in KEYS if values[key] is None] == list(KEYS)


def test_escapes_is_none_while_no_defect_row_has_an_escaped_value() -> None:
    values = kpis.measure(records(defects=[defect_row("crash", "")]), [est("a")], BOXES)
    assert values["escapes"] is None


def test_escapes_is_counted_once_any_row_has_an_escaped_value() -> None:
    for escaped in ("none", "outside"):
        values = kpis.measure(records(defects=[defect_row("crash", escaped)]), [est("a")], BOXES)
        assert values["escapes"] == 0


def test_turnaround_is_the_percent_of_changes_within_the_upper_bound_bound_included() -> None:
    changes = [
        est("a", minutes=50, minutes_high=60),
        est("b", minutes=60, minutes_high=60),
        est("c", minutes=70, minutes_high=60),
        est("d", minutes=10),
        est("e", minutes_high=60),
    ]
    assert kpis.measure(records(), changes, BOXES)["turnaround"] == pytest.approx(200 / 3)


def test_cost_is_the_percent_of_changes_within_the_upper_bound_bound_included() -> None:
    changes = [
        est("a", cost=5.0, cost_high=10.0),
        est("b", cost=10.0, cost_high=10.0),
        est("c", cost=10.5, cost_high=10.0),
        est("d", cost=1.0),
        est("e", cost_high=10.0),
    ]
    assert kpis.measure(records(), changes, BOXES)["cost"] == pytest.approx(200 / 3)


def test_escapes_counts_crash_and_wrong_defects_that_escaped_a_change_of_the_window() -> None:
    defects = [
        defect_row("crash", "a"),
        defect_row("wrong", "b"),
        defect_row("rough", "a"),
        defect_row("crash", "none"),
        defect_row("crash", ""),
        defect_row("crash", "outside"),
    ]
    values = kpis.measure(records(defects=defects), [est("a"), est("b")], BOXES)
    assert values["escapes"] == 2


def test_qa_pack_is_the_median_seconds_of_the_windows_qa_pack_calls() -> None:
    calls = [
        call_row("a", "qa pack", "100"),
        call_row("b", "qa pack", "300"),
        call_row("a", "qa pack", "200"),
        call_row("a", "qa pack", ""),
        call_row("a", "qa pass", "9999"),
        call_row("outside", "qa pack", "9999"),
    ]
    values = kpis.measure(records(calls=calls), [est("a"), est("b")], BOXES)
    assert values["qa-pack"] == pytest.approx(200.0)


def test_qa_pack_of_an_even_number_of_calls_is_the_mean_of_the_middle_two() -> None:
    calls = [call_row("a", "qa pack", "100"), call_row("a", "qa pack", "200")]
    assert kpis.measure(records(calls=calls), [est("a")], BOXES)["qa-pack"] == pytest.approx(150.0)


def test_qa_pack_without_a_call_with_seconds_is_none() -> None:
    calls = [call_row("a", "qa pack", ""), call_row("a", "qa pass", "5")]
    assert kpis.measure(records(calls=calls), [est("a")], BOXES)["qa-pack"] is None


def test_qa_engineer_is_the_longest_qa_engineer_run_of_the_window() -> None:
    times = [
        time_row("a", "qa-engineer", "8.2"),
        time_row("b", "qa-engineer", "5.0"),
        time_row("a", "code-reviewer", "30.0"),
        time_row("outside", "qa-engineer", "99.0"),
    ]
    values = kpis.measure(records(times=times), [est("a"), est("b")], BOXES)
    assert values["qa-engineer"] == pytest.approx(8.2)


def test_qa_engineer_without_a_run_is_none() -> None:
    times = [time_row("a", "code-reviewer", "30.0")]
    assert kpis.measure(records(times=times), [est("a")], BOXES)["qa-engineer"] is None


def test_lead_share_is_the_changes_cost_less_its_agents_per_kind() -> None:
    runs = [
        ledger_row("2026-12-01", "code-reviewer", "4", change="t1"),
        ledger_row("2026-12-01", "software-engineer", "6", change="t1"),
        ledger_row("2026-12-01", "code-reviewer", "", change="t2"),
        ledger_row("2026-12-01", "code-reviewer", "10", change="o1"),
        ledger_row("2026-12-01", "code-reviewer", "99", change="outside"),
        ledger_row("2026-12-01", "lead", "50", change="t3"),  # t3 has no cost: not counted
    ]
    changes = [
        est("t1", cost=20.0, kind="team"),
        est("t2", cost=10.0, kind="team"),
        est("t3", cost=None, kind="team"),
        est("o1", cost=40.0, kind="other"),
        est("nokind", cost=30.0),
    ]
    values = kpis.measure(records(runs=runs), changes, BOXES)
    assert values["lead-share-team"] == pytest.approx(100 * (30 - 10) / 30)
    assert values["lead-share-other"] == pytest.approx(100 * (40 - 10) / 40)
    assert "lead-share" not in values
    assert list(values) == list(KEYS)


def test_lead_share_of_a_kind_without_a_costed_change_is_none() -> None:
    changes = [est("t1", cost=None, kind="team"), est("t2", cost=0.0, kind="team")]
    values = kpis.measure(records(), changes, BOXES)
    assert values["lead-share-team"] is None
    assert values["lead-share-other"] is None


def test_overruns_is_the_percent_of_runs_longer_than_their_roles_box() -> None:
    times = [
        time_row("a", "test-engineer", "10.01"),
        time_row("a", "software-engineer", "10.0"),
        time_row("b", "Explore", "20.5"),
        time_row("b", "Explore", "20.0"),
        time_row("outside", "devops-engineer", "99.0"),
    ]
    values = kpis.measure(records(times=times), [est("a"), est("b")], BOXES)
    assert values["overruns"] == pytest.approx(50.0)


def test_overruns_without_a_run_is_none() -> None:
    times = [time_row("outside", "devops-engineer", "99.0")]
    assert kpis.measure(records(times=times), [est("a")], BOXES)["overruns"] is None


# --- judge and show --------------------------------------------------------------


def target(bound: str | None, value: float | None) -> Target:
    return Target("qa-pack", "QA pack time", "s", bound, value)


@pytest.mark.parametrize(
    ("bound", "limit", "value", "verdict"),
    [
        ("<=", 150.0, 150.0, "met"),
        ("<=", 150.0, 149.0, "met"),
        ("<=", 150.0, 150.5, "not met"),
        (">=", 80.0, 80.0, "met"),
        (">=", 80.0, 99.0, "met"),
        (">=", 80.0, 79.5, "not met"),
    ],
)
def test_judge_compares_the_value_with_the_bound_the_bound_included(
    bound: str, limit: float, value: float, verdict: str
) -> None:
    assert kpis.judge(target(bound, limit), value) == verdict


def test_judge_says_no_data_for_none() -> None:
    assert kpis.judge(target("<=", 150.0), None) == "no data"


def test_judge_says_trend_for_a_target_without_a_bound() -> None:
    assert kpis.judge(target(None, None), 42.0) == "trend"
    assert kpis.judge(target(None, None), None) == "trend"


@pytest.mark.parametrize(
    ("unit", "value", "text"),
    [
        ("%", 75.0, "75%"),
        ("%", 74.6, "75%"),
        ("s", 129.4, "129 s"),
        ("defects", 0.0, "0 defects"),
        ("defects", 1.0, "1 defect"),
        ("defects", 2.0, "2 defects"),
        ("min", 8.24, "8.2 min"),
        ("min", 20.0, "20.0 min"),
        ("$", 0.27, "$0.27"),
        ("$", 0.0, "$0.00"),
        ("$", 12.0, "$12.00"),
        ("runs", 1.8, "1.8 runs"),
        ("runs", 1.0, "1.0 runs"),
        ("runs", 2.0, "2.0 runs"),
    ],
)
def test_show_formats_a_value_by_its_unit(unit: str, value: float, text: str) -> None:
    assert kpis.show(unit, value) == text


@pytest.mark.parametrize("unit", ["%", "s", "min", "defects"])
def test_show_of_none_is_a_dash(unit: str) -> None:
    assert kpis.show(unit, None) == "-"


# --- table -----------------------------------------------------------------------

TARGETS = [
    Target("turnaround", "Turnaround", "%", ">=", 80.0),
    Target("cost", "Cost per change", "%", ">=", 90.0),
    Target("escapes", "Escaped defects", "defects", "<=", 0.0),
    Target("qa-pack", "QA pack time", "s", "<=", 150.0),
    Target("qa-engineer", "QA engineer time", "min", "<=", 20.0),
    Target("lead-share-team", "Lead's share of cost", "%", None, None),
]


def test_table_has_one_column_per_window_oldest_first_and_one_row_per_target() -> None:
    changes = [
        est("a", archived="2026-12-01", minutes=50, minutes_high=60, cost=5, cost_high=10),
        est("b", "2026-12-02", cost=5, cost_high=10, minutes=70, minutes_high=60, kind="team"),
        est("c", archived="2026-12-03", minutes=30, minutes_high=60, cost=20, cost_high=10),
    ]
    team = records(
        estimates=changes,
        runs=[ledger_row("2026-12-02", "code-reviewer", "1", change="b")],
        times=[time_row("b", "qa-engineer", "25.0")],
        calls=[call_row("a", "qa pack", "129.4")],
        defects=[defect_row("crash", "b")],
    )
    assert kpis.table(team, TARGETS, BOXES, 2) == [
        "**Newest window, changes 2-3:** 0 met, 4 not met "
        "(Turnaround, Cost per change, Escaped defects, QA engineer time), "
        "1 without data, 1 trend.",
        "",
        "| KPI | Target | 1 (1 change) | 2-3 (newest) |",
        "|---|---|---:|---:|",
        "| Turnaround | ≥ 80% | 100% ✓ | **50% ✗** |",
        "| Cost per change | ≥ 90% | 100% ✓ | **50% ✗** |",
        "| Escaped defects | 0 defects | 0 defects ✓ | **1 defect ✗** |",
        "| QA pack time | ≤ 150 s | 129 s ✓ | - |",
        "| QA engineer time | ≤ 20 min | - | **25.0 min ✗** |",
        "| Lead's share of cost | trend | - | 80% |",
        "",
        "✓ met, ✗ not met, - no data; trend: no target yet. "
        "Each column is a window of 2 changes of the estimates record, counted from 1, "
        "oldest first; the oldest may hold fewer.",
    ]


def test_table_of_a_one_change_newest_window_omits_the_not_met_names() -> None:
    lines = kpis.table(records(estimates=[est("a")]), TARGETS, BOXES, 8)
    assert lines[:4] == [
        "**Newest window, changes 1:** 0 met, 0 not met, 5 without data, 1 trend.",
        "",
        "| KPI | Target | 1 (1 change, newest) |",
        "|---|---|---:|",
    ]
    assert lines[4] == "| Turnaround | ≥ 80% | - |"


def test_table_headings_number_the_windows_from_one() -> None:
    team = records(estimates=[est(f"c{n}") for n in range(17)])
    lines = kpis.table(team, TARGETS, BOXES, 8)
    assert lines[2] == "| KPI | Target | 1 (1 change) | 2-9 | 10-17 (newest) |"
    assert lines[3] == "|---|---|---:|---:|---:|"
    assert lines[0].startswith("**Newest window, changes 10-17:**")


def test_table_at_the_team_window_names_windows_of_10_changes() -> None:
    team = records(estimates=[est(f"c{n}") for n in range(12)])
    lines = kpis.table(team, TARGETS, BOXES, estimate_bias.WINDOW)
    assert lines[2] == "| KPI | Target | 1-2 | 3-12 (newest) |"
    assert lines[0].startswith("**Newest window, changes 3-12:**")
    assert lines[-1].startswith(
        "✓ met, ✗ not met, - no data; trend: no target yet. Each column is a window of 10 changes"
    )


def test_table_without_a_window_is_the_header_and_the_target_rows_only() -> None:
    assert kpis.table(records(), TARGETS, BOXES, 8) == [
        "| KPI | Target |",
        "|---|---|",
        "| Turnaround | ≥ 80% |",
        "| Cost per change | ≥ 90% |",
        "| Escaped defects | 0 defects |",
        "| QA pack time | ≤ 150 s |",
        "| QA engineer time | ≤ 20 min |",
        "| Lead's share of cost | trend |",
    ]


@pytest.mark.parametrize(
    ("target", "text"),
    [
        (Target("k", "K", "%", ">=", 80.0), "≥ 80%"),
        (Target("k", "K", "s", "<=", 150.0), "≤ 150 s"),
        (Target("k", "K", "min", "<=", 20.0), "≤ 20 min"),
        (Target("k", "K", "defects", "<=", 0.0), "0 defects"),
        (Target("k", "K", "defects", "<=", 2.0), "≤ 2 defects"),
        (Target("k", "K", "%", None, None), "trend"),
    ],
)
def test_target_text_writes_the_bound_with_its_unit(target: Target, text: str) -> None:
    assert kpis.target_text(target) == text


def test_table_lines_have_no_trailing_spaces() -> None:
    lines = kpis.table(records(estimates=[est("a")]), TARGETS, BOXES, 8)
    assert lines
    assert all(line == line.rstrip() for line in lines)


# --- outliers --------------------------------------------------------------------


def test_outliers_keep_the_items_at_least_factor_times_the_median_largest_first() -> None:
    items = [("a", 10.0), ("d", 30.0), ("c", 20.0), ("b", 30.0), ("e", 1.0)]
    assert kpis.outliers(items, 1.5, 5) == [("b", 30.0, 1.5), ("d", 30.0, 1.5)]


def test_outliers_include_an_item_exactly_factor_times_the_median() -> None:
    items = [("a", 10.0), ("b", 20.0), ("c", 30.0)]
    assert kpis.outliers(items, 1.0, 5) == [("c", 30.0, 1.5), ("b", 20.0, 1.0)]
    assert kpis.outliers(items, 1.5, 5) == [("c", 30.0, 1.5)]
    assert kpis.outliers(items, 2.0, 5) == []


def test_outliers_are_at_most_top() -> None:
    items = [("a", 1.0), ("b", 1.0), ("c", 1.0), ("g", 1.0), ("d", 9.0), ("e", 8.0), ("f", 7.0)]
    assert kpis.outliers(items, 3.0, 2) == [("d", 9.0, 9.0), ("e", 8.0, 8.0)]


def test_outliers_of_nothing_or_of_only_zeros_are_empty() -> None:
    assert kpis.outliers([], 3.0, 5) == []
    assert kpis.outliers([("a", 0.0), ("b", 0.0)], 3.0, 5) == []


def test_outliers_take_the_median_of_the_values_above_zero() -> None:
    items = [("a", 0.0), ("b", 0.0), ("c", 0.0), ("d", 0.0), ("p", 10.0), ("s", 40.0)]
    assert kpis.outliers(items, 1.5, 5) == [("s", 40.0, 1.6)]
    assert kpis.outliers([("a", 0.0), ("b", 0.0), ("c", 0.0), ("s", 30.0)], 1.0, 5) == [
        ("s", 30.0, 1.0)
    ]


# --- outlier_tables --------------------------------------------------------------


def test_outlier_tables_give_the_three_parts_with_their_caption_and_table() -> None:
    times = [
        time_row("a", "code-reviewer", "2.0"),
        time_row("a", "test-engineer", "2.0"),
        time_row("a", "software-engineer", "2.0"),
        time_row("a", "devops-engineer", "8.0"),
        time_row("z", "code-reviewer", "500.0"),
    ]
    tests = [
        {"test": f"t{n}", "seconds": s} for n, s in enumerate(["0.10", "0.10", "0.12", "0.90"])
    ]
    qa = [{"id": "S-1", "seconds": "10.0"}, {"id": "S-2", "seconds": "10.0"}]
    qa += [{"id": "S-3", "seconds": "40.0"}]
    for row in qa:
        row["title"] = "Slow one" if row["id"] == "S-3" else "Fast"
        row["areas"] = "db cli" if row["id"] == "S-3" else "x"
    assert kpis.outlier_tables(times, tests, qa, ["a"], 3.0, 5) == [
        "**Agent runs of the last 1 changes:** median 2.0 min, "
        "at 3× the median or more (at most 5 shown).",
        "",
        "| Role | Change | Minutes | × median |",
        "|---|---|---:|---:|",
        "| devops-engineer | a | 8.0 | 4× |",
        "",
        "**Tests (one serial run):** median 0.11 s, at 3× the median or more (at most 5 shown).",
        "",
        "| Test | File | Seconds | × median |",
        "|---|---|---:|---:|",
        "| t3 | - | 0.90 | 8× |",
        "",
        "**QA scenarios:** median 10.00 s, at 3× the median or more (at most 5 shown).",
        "",
        "| Scenario | Title | Areas | Seconds | × median |",
        "|---|---|---|---:|---:|",
        "| S-3 | Slow one | db, cli | 40.00 | 4× |",
    ]


def test_outlier_tables_of_parts_without_times_are_a_caption_alone_and_top_limits_rows() -> None:
    times = [time_row("a", "test-engineer", "1.0")] * 3
    times += [time_row("a", "software-engineer", "5.0"), time_row("a", "code-reviewer", "6.0")]
    assert kpis.outlier_tables(times, [], [], ["a"], 2.5, 1) == [
        "**Agent runs of the last 1 changes:** median 1.0 min, "
        "at 2.5× the median or more (at most 1 shown).",
        "",
        "| Role | Change | Minutes | × median |",
        "|---|---|---:|---:|",
        "| code-reviewer | a | 6.0 | 6× |",
        "",
        "**Tests (one serial run):** no times recorded.",
        "",
        "**QA scenarios:** no times recorded.",
    ]


def test_outlier_tables_of_a_part_without_an_outlier_say_none_with_its_median() -> None:
    times = [time_row("a", "test-engineer", "1.0"), time_row("a", "software-engineer", "2.0")]
    lines = kpis.outlier_tables(times, [], [], ["a"], 3.0, 5)
    assert lines[:3] == [
        "**Agent runs of the last 1 changes:** median 1.5 min, "
        "at 3× the median or more (at most 5 shown).",
        "",
        "_None at 3× the median or more._",
    ]


def test_outlier_tables_caption_shows_the_median_of_the_values_above_zero() -> None:
    seconds = ["0.000"] * 5 + ["0.10", "0.20", "1.00"]
    tests = [{"test": f"t{n}", "seconds": s} for n, s in enumerate(seconds)]
    qa = [{"id": f"S-{n}", "seconds": "0.000"} for n in range(3)]
    lines = kpis.outlier_tables([], tests, qa, ["a"], 3.0, 5)
    start = lines.index(
        "**Tests (one serial run):** median 0.20 s, at 3× the median or more (at most 5 shown)."
    )
    assert lines[start + 4] == "| t7 | - | 1.00 | 5× |"
    assert lines[-1] == "**QA scenarios:** no times recorded."


def test_outlier_tables_split_a_test_id_into_name_and_file() -> None:
    tests = [{"test": f"tests/unit/test_foo.py::test_{n}", "seconds": "0.10"} for n in range(3)]
    tests.append({"test": "tests/unit/test_foo.py::test_big_thing[a_b-1]", "seconds": "5.00"})
    lines = kpis.outlier_tables([], tests, [], ["a"], 3.0, 5)
    assert "| big thing[a_b-1] | `unit/test_foo.py` | 5.00 | 50× |" in lines


def test_outlier_tables_write_a_pipe_in_a_text_cell_escaped() -> None:
    tests = [{"test": f"t{n}", "seconds": "0.10"} for n in range(3)]
    tests.append({"test": "f.py::test_a|b", "seconds": "5.00"})
    qa = [{"id": f"S-{n}", "seconds": "1.0", "title": "t", "areas": "x"} for n in range(3)]
    qa.append({"id": "S-9", "seconds": "50.0", "title": "a|b", "areas": "c|d"})
    lines = kpis.outlier_tables([], tests, qa, ["a"], 3.0, 5)
    assert "| a\\|b | `f.py` | 5.00 | 50× |" in lines
    assert "| S-9 | a\\|b | c\\|d | 50.00 | 50× |" in lines


# --- change_lines ----------------------------------------------------------------

ESTIMATE = PlanEstimate(10.0, 23.0, 45, 90)


def only(key: str, name: str, unit: str, bound: str | None, value: float | None) -> list[Target]:
    return [Target(key, name, unit, bound, value)]


def lines_of(
    targets: list[Target],
    team: Records | None = None,
    estimate: PlanEstimate | None = ESTIMATE,
    minutes: int | None = 62,
    session_cost: float = 0.0,
) -> list[str]:
    return kpis.change_lines(
        team or records(), "chg", targets, BOXES, estimate, minutes, session_cost
    )


TURNAROUND = only("turnaround", "Turnaround", "%", ">=", 80.0)
COST = only("cost", "Cost per change", "%", ">=", 90.0)
QA_PACK = only("qa-pack", "QA pack time", "s", "<=", 150.0)
QA_ENGINEER = only("qa-engineer", "QA engineer time", "min", "<=", 20.0)
SHARE_TEAM = only("lead-share-team", "Lead's share of cost, team changes", "%", None, None)
SHARE_OTHER = only("lead-share-other", "Lead's share of cost, other changes", "%", None, None)


def plan_of(kind: str) -> PlanEstimate:
    return PlanEstimate(10.0, 23.0, 45, 90, kind)


OVERRUNS = only("overruns", "Time-box overruns", "%", "<=", 10.0)


@pytest.mark.parametrize(("minutes", "verdict"), [(62, "met"), (90, "met"), (91, "not met")])
def test_the_turnaround_line_judges_the_minutes_against_the_upper_bound(
    minutes: int, verdict: str
) -> None:
    assert lines_of(TURNAROUND, minutes=minutes) == [
        f"- Turnaround: {minutes} min from G1, estimate 45-90: {verdict}"
    ]


def test_the_turnaround_line_without_an_estimate() -> None:
    assert lines_of(TURNAROUND, estimate=None) == ["- Turnaround: 62 min from G1, no estimate"]


def test_the_turnaround_line_without_minutes_asks_for_g1() -> None:
    assert lines_of(TURNAROUND, minutes=None) == ["- Turnaround: no G1 time; give --g1"]
    assert lines_of(TURNAROUND, estimate=None, minutes=None) == [
        "- Turnaround: no G1 time; give --g1"
    ]


def agent_costs() -> Records:
    return records(
        runs=[
            ledger_row("2026-12-03", "code-reviewer", "4.00", change="chg"),
            ledger_row("2026-12-03", "software-engineer", "2.10", change="chg"),
            ledger_row("2026-12-03", "code-reviewer", "99.00", change="other"),
        ]
    )


def test_the_cost_line_adds_the_session_cost_to_the_changes_agents() -> None:
    assert lines_of(COST, agent_costs(), session_cost=12.3) == [
        "- Cost per change: $18.40 (agents $6.10, Lead $12.30), estimate $10-23: met"
    ]


def test_the_cost_line_is_not_met_above_the_upper_bound_and_met_at_it() -> None:
    over = lines_of(COST, agent_costs(), session_cost=20.0)
    assert over == [
        "- Cost per change: $26.10 (agents $6.10, Lead $20.00), estimate $10-23: not met"
    ]
    team = records(runs=[ledger_row("2026-12-03", "code-reviewer", "10", change="chg")])
    assert lines_of(COST, team, session_cost=13.0) == [
        "- Cost per change: $23.00 (agents $10.00, Lead $13.00), estimate $10-23: met"
    ]


def test_the_cost_line_shows_the_estimate_bounds_with_g_and_can_lack_an_estimate() -> None:
    estimate = PlanEstimate(7.5, 14.0, 1, 2)
    assert lines_of(COST, agent_costs(), estimate=estimate, session_cost=1.0) == [
        "- Cost per change: $7.10 (agents $6.10, Lead $1.00), estimate $7.5-14: met"
    ]
    assert lines_of(COST, agent_costs(), estimate=None, session_cost=12.3) == [
        "- Cost per change: $18.40 (agents $6.10, Lead $12.30), no estimate"
    ]


def test_the_escapes_line_says_they_are_counted_at_retros() -> None:
    targets = only("escapes", "Escaped defects", "defects", "<=", 0.0)
    assert lines_of(targets) == ["- Escaped defects: counted at retros, once found"]


def test_the_qa_pack_line_gives_the_median_of_the_changes_qa_end_passes() -> None:
    team = records(
        calls=[
            call_row("chg", "qa pack", "120"),
            call_row("chg", "qa pack", "138"),
            call_row("chg", "qa pass", "1"),
            call_row("other", "qa pack", "9999"),
        ]
    )
    assert lines_of(QA_PACK, team) == [
        "- QA pack time: 129 s, the median of 2 qa-end passes: met (≤ 150 s)"
    ]
    assert lines_of(only("qa-pack", "QA pack time", "s", "<=", 100.0), team) == [
        "- QA pack time: 129 s, the median of 2 qa-end passes: not met (≤ 100 s)"
    ]


def test_the_qa_pack_line_without_a_pass() -> None:
    team = records(calls=[call_row("chg", "qa pass", "1")])
    assert lines_of(QA_PACK, team) == ["- QA pack time: no qa-end pass"]


def test_the_qa_engineer_line_gives_the_longest_run() -> None:
    one = records(times=[time_row("chg", "qa-engineer", "8.2")])
    assert lines_of(QA_ENGINEER, one) == [
        "- QA engineer time: 8.2 min, the longest of 1 run: met (≤ 20 min)"
    ]
    two = records(
        times=[
            time_row("chg", "qa-engineer", "5.0"),
            time_row("chg", "qa-engineer", "8.2"),
            time_row("other", "qa-engineer", "99.0"),
        ]
    )
    assert lines_of(QA_ENGINEER, two) == [
        "- QA engineer time: 8.2 min, the longest of 2 runs: met (≤ 20 min)"
    ]
    slow = records(times=[time_row("chg", "qa-engineer", "25.0")])
    assert lines_of(QA_ENGINEER, slow) == [
        "- QA engineer time: 25.0 min, the longest of 1 run: not met (≤ 20 min)"
    ]


def test_the_qa_engineer_line_without_a_run() -> None:
    team = records(times=[time_row("chg", "code-reviewer", "5.0")])
    assert lines_of(QA_ENGINEER, team) == ["- QA engineer time: no QA engineer run"]


AGENT_5 = records(runs=[ledger_row("2026-12-03", "code-reviewer", "5", change="chg")])


def test_the_lead_share_line_is_the_session_cost_against_session_plus_agents() -> None:
    assert lines_of(SHARE_TEAM, AGENT_5, plan_of("team"), session_cost=10.0) == [
        "- Lead's share of cost, team changes: 67% (trend)"
    ]
    assert lines_of(SHARE_OTHER, AGENT_5, plan_of("other"), session_cost=10.0) == [
        "- Lead's share of cost, other changes: 67% (trend)"
    ]


def test_the_lead_share_line_with_a_target_judges_it() -> None:
    under = only("lead-share-team", "Lead's share of cost, team changes", "%", "<=", 70.0)
    over = only("lead-share-team", "Lead's share of cost, team changes", "%", "<=", 60.0)
    assert lines_of(under, AGENT_5, plan_of("team"), session_cost=10.0) == [
        "- Lead's share of cost, team changes: 67%: met (≤ 70%)"
    ]
    assert lines_of(over, AGENT_5, plan_of("team"), session_cost=10.0) == [
        "- Lead's share of cost, team changes: 67%: not met (≤ 60%)"
    ]


def test_the_lead_share_line_without_any_cost() -> None:
    assert lines_of(SHARE_TEAM, estimate=plan_of("team")) == [
        "- Lead's share of cost, team changes: no cost recorded"
    ]
    assert lines_of(SHARE_OTHER, estimate=plan_of("other")) == [
        "- Lead's share of cost, other changes: no cost recorded"
    ]


def test_a_team_change_shows_only_the_team_share_line_and_an_other_change_only_the_other() -> None:
    both = [*SHARE_TEAM, *SHARE_OTHER]
    assert lines_of(both, AGENT_5, plan_of("team"), session_cost=10.0) == [
        "- Lead's share of cost, team changes: 67% (trend)"
    ]
    assert lines_of(both, AGENT_5, plan_of("other"), session_cost=10.0) == [
        "- Lead's share of cost, other changes: 67% (trend)"
    ]


NO_KIND = "no kind in the work plan row; set its Kind to team or other"


@pytest.mark.parametrize(
    ("estimate", "says"),
    [(None, "no estimate"), (ESTIMATE, NO_KIND)],
    ids=["no estimate", "no kind"],
)
def test_the_lead_share_lines_without_a_kind_say_so_for_both(
    estimate: PlanEstimate | None, says: str
) -> None:
    both = [*SHARE_TEAM, *SHARE_OTHER]
    assert lines_of(both, AGENT_5, estimate, session_cost=10.0) == [
        f"- Lead's share of cost, team changes: {says}",
        f"- Lead's share of cost, other changes: {says}",
    ]


def test_the_overruns_line_counts_the_runs_over_their_box() -> None:
    times = [time_row("chg", "code-reviewer", "4.0") for _ in range(12)]
    times += [time_row("chg", "devops-engineer", "14.1"), time_row("chg", "test-engineer", "10.0")]
    times += [time_row("other", "devops-engineer", "99.0")]
    assert lines_of(OVERRUNS, records(times=times)) == [
        "- Time-box overruns: 7%, 1 of 14 runs: met (≤ 10%); "
        "over: devops-engineer 14.1 min (box 10)"
    ]


def test_the_overruns_line_lists_every_run_over_in_run_order_with_its_box() -> None:
    times = [
        time_row("chg", "devops-engineer", "14.1"),
        time_row("chg", "test-engineer", "3.0"),
        time_row("chg", "Explore", "25.0"),
    ]
    assert lines_of(OVERRUNS, records(times=times)) == [
        "- Time-box overruns: 67%, 2 of 3 runs: not met (≤ 10%); "
        "over: devops-engineer 14.1 min (box 10), Explore 25.0 min (box 20)"
    ]


def test_the_overruns_line_without_an_overrun_has_no_over_part() -> None:
    times = [time_row("chg", "test-engineer", "3.0")]
    assert lines_of(OVERRUNS, records(times=times)) == [
        "- Time-box overruns: 0%, 0 of 1 run: met (≤ 10%)"
    ]


def test_the_overruns_line_without_a_run() -> None:
    assert lines_of(OVERRUNS) == ["- Time-box overruns: no agent run"]


def test_change_lines_follow_the_order_of_the_targets() -> None:
    forward = lines_of([*COST, *TURNAROUND])
    backward = lines_of([*TURNAROUND, *COST])
    assert [line.split(":")[0] for line in forward] == ["- Cost per change", "- Turnaround"]
    assert forward == backward[::-1]
