"""Tests of the chart data computed from the ledger, work records and estimates (D3)."""

import pytest

from team_lib import analysis
from team_lib.estimates import Estimate


def est(change: str, **fields: float | int | str | None) -> Estimate:
    """An estimate with every field not given empty."""
    base: dict[str, float | int | str | None] = {
        "change": change,
        "archived": "2026-11-25",
        "size": None,
        "groups": None,
        "files": None,
        "cost_low": None,
        "cost_high": None,
        "cost": None,
        "minutes_low": None,
        "minutes_high": None,
        "minutes": None,
    }
    return Estimate(**{**base, **fields})  # type: ignore[arg-type]  # the dict is built above


def test_range_and_actual_gives_low_high_and_actual_as_floats() -> None:
    row = est("a", cost_low=8, cost_high=12, cost=10, minutes_low=40, minutes_high=60, minutes=50)
    cost = analysis.range_and_actual(row, "cost")
    assert cost == (8.0, 12.0, 10.0)
    assert cost is not None
    assert all(isinstance(value, float) for value in cost)
    minutes = analysis.range_and_actual(row, "minutes")
    assert minutes == (40.0, 60.0, 50.0)
    assert minutes is not None
    assert all(isinstance(value, float) for value in minutes)


@pytest.mark.parametrize("missing", ["cost_low", "cost_high", "cost"])
def test_range_and_actual_is_none_when_any_value_is_missing(missing: str) -> None:
    fields: dict[str, float | int | str | None] = {"cost_low": 8, "cost_high": 12, "cost": 10}
    fields[missing] = None
    assert analysis.range_and_actual(est("a", **fields), "cost") is None
    assert analysis.range_and_actual(est("a", **fields), "minutes") is None


def nonzero(counts: dict[str, int]) -> dict[str, int]:
    return {key: value for key, value in counts.items() if value}


# --- the window and the actual costs ---------------------------------------------


def test_actual_costs_are_the_last_estimates_with_a_cost_in_archive_order() -> None:
    estimates = [
        est("a", cost=1.0),
        est("b"),
        est("c", cost=3.0),
        est("d", cost=4.0),
        est("e"),
        est("f", cost=6.0),
    ]
    assert analysis.actual_costs(estimates, 3) == [("c", 3.0), ("d", 4.0), ("f", 6.0)]


def test_actual_costs_with_fewer_than_last_gives_all_of_them() -> None:
    assert analysis.actual_costs([est("a", cost=1.0), est("b")], 5) == [("a", 1.0)]


@pytest.mark.parametrize("estimates", [[], [est("a")]])
def test_actual_costs_of_nothing_is_empty(estimates: list[Estimate]) -> None:
    assert analysis.actual_costs(estimates, 3) == []


def test_actual_costs_of_a_window_of_zero_is_empty() -> None:
    assert analysis.actual_costs([est("a", cost=1.0)], 0) == []


def test_last_changes_maps_the_last_changes_with_minutes_in_archive_order() -> None:
    estimates = [
        est("a", minutes=10),
        est("b", cost=2.0),
        est("c", minutes=30),
        est("d", minutes=40),
    ]
    window = analysis.last_changes(estimates, 2)
    assert window == {"c": 30, "d": 40}
    assert list(window) == ["c", "d"]


def test_last_changes_of_nothing_is_empty() -> None:
    assert analysis.last_changes([], 4) == {}
    assert analysis.last_changes([est("a", minutes=1)], 0) == {}


# --- cost ------------------------------------------------------------------------


def ledger_row(
    agent: str, cost: str, date: str = "2026-11-25", model: str = "big"
) -> dict[str, str]:
    return {"agent": agent, "cost_usd": cost, "date": date, "model": model}


def test_cost_by_sums_the_cost_per_field_largest_first() -> None:
    rows = [
        ledger_row("qa", "1.5"),
        ledger_row("lead", "10"),
        ledger_row("qa", "2.0", model="small"),
        ledger_row("review", "3.25"),
    ]
    assert analysis.cost_by(rows, "agent") == [("lead", 10.0), ("qa", 3.5), ("review", 3.25)]
    assert analysis.cost_by(rows, "model") == [("big", 14.75), ("small", 2.0)]


def test_cost_by_counts_a_row_without_a_cost_as_zero() -> None:
    rows = [ledger_row("qa", ""), ledger_row("lead", "2.0"), ledger_row("qa", "")]
    assert analysis.cost_by(rows, "agent") == [("lead", 2.0), ("qa", 0.0)]


def test_cost_by_of_nothing_is_empty() -> None:
    assert analysis.cost_by([], "agent") == []


def test_the_day_legend_names_the_two_stacks() -> None:
    assert analysis.DAY_LEGEND == ["Lead sessions", "agents"]


def test_cost_per_day_stacks_the_lead_and_the_agents_in_date_order() -> None:
    rows = [
        ledger_row("qa", "1.0", date="2026-11-26"),
        ledger_row("lead", "4.0", date="2026-11-26"),
        ledger_row("review", "0.5", date="2026-11-24"),
        ledger_row("lead", "2.0", date="2026-11-26", model="small"),
        ledger_row("lead", "", date="2026-11-24"),
    ]
    assert analysis.cost_per_day(rows) == [
        ("2026-11-24", [0.0, 0.5]),
        ("2026-11-26", [6.0, 1.0]),
    ]


def test_cost_per_day_of_nothing_is_empty() -> None:
    assert analysis.cost_per_day([]) == []


# --- work records ----------------------------------------------------------------


def record(agent: str, record_state: str = "yes", findings: str = "") -> dict[str, str]:
    return {"agent": agent, "record": record_state, "findings": findings}


def test_runs_by_record_counts_the_states_per_agent_most_runs_first() -> None:
    records = [
        record("qa"),
        record("review"),
        record("review", "missing"),
        record("review"),
        record("review", "malformed"),
        record("qa", "missing"),
        record("lone"),
    ]
    result = analysis.runs_by_record(records)
    assert [agent for agent, _ in result][:2] == ["review", "qa"]
    assert result[2][0] == "lone"
    by_agent = {agent: nonzero(counts) for agent, counts in result}
    assert by_agent == {
        "review": {"yes": 2, "missing": 1, "malformed": 1},
        "qa": {"yes": 1, "missing": 1},
        "lone": {"yes": 1},
    }


def test_runs_by_record_of_nothing_is_empty() -> None:
    assert analysis.runs_by_record([]) == []


def test_findings_by_severity_counts_per_agent_and_leaves_out_agents_without_any() -> None:
    records = [
        record("review", findings="F-01:major F-02:minor F-03:minor"),
        record("review", findings="F-04:blocker"),
        record("qa", findings="F-01:nit"),
        record("builder"),
    ]
    result = analysis.findings_by_severity(records)
    assert {agent: nonzero(counts) for agent, counts in result} == {
        "review": {"blocker": 1, "major": 1, "minor": 2},
        "qa": {"nit": 1},
    }


def test_findings_by_severity_of_nothing_is_empty() -> None:
    assert analysis.findings_by_severity([]) == []
    assert analysis.findings_by_severity([record("qa")]) == []


# --- as_stacks -------------------------------------------------------------------


def test_as_stacks_orders_the_keys_by_total_and_the_counts_in_that_order() -> None:
    counts = [
        ("qa", {"minor": 1, "major": 5}),
        ("review", {"minor": 5, "blocker": 1}),
    ]
    keys, stacks = analysis.as_stacks(counts)
    assert keys == ["minor", "major", "blocker"]
    assert stacks == [("qa", [1.0, 5.0, 0.0]), ("review", [5.0, 0.0, 1.0])]


def test_as_stacks_breaks_a_tie_by_name() -> None:
    keys, stacks = analysis.as_stacks([("x", {"b": 2, "a": 2, "c": 3})])
    assert keys == ["c", "a", "b"]
    assert stacks == [("x", [3.0, 2.0, 2.0])]


def test_as_stacks_keeps_the_labels_in_the_given_order() -> None:
    _, stacks = analysis.as_stacks([("z", {"k": 1}), ("a", {"k": 2})])
    assert [label for label, _ in stacks] == ["z", "a"]


def test_as_stacks_of_nothing_is_empty() -> None:
    assert analysis.as_stacks([]) == ([], [])


# --- estimates and outcomes ------------------------------------------------------

EMPTY_OUTCOMES = {
    "cost": {"below": 0, "inside": 0, "above": 0},
    "minutes": {"below": 0, "inside": 0, "above": 0},
}


def test_estimate_outcomes_counts_below_inside_and_above_with_bounds_inside() -> None:
    estimates = [
        est(
            "below",
            cost_low=10,
            cost_high=20,
            cost=9.99,
            minutes_low=10,
            minutes_high=20,
            minutes=5,
        ),
        est("low", cost_low=10, cost_high=20, cost=10, minutes_low=10, minutes_high=20, minutes=10),
        est(
            "high", cost_low=10, cost_high=20, cost=20, minutes_low=10, minutes_high=20, minutes=20
        ),
        est("mid", cost_low=10, cost_high=20, cost=15, minutes_low=10, minutes_high=20, minutes=15),
        est(
            "above",
            cost_low=10,
            cost_high=20,
            cost=20.01,
            minutes_low=10,
            minutes_high=20,
            minutes=21,
        ),
    ]
    assert analysis.estimate_outcomes(estimates) == {
        "cost": {"below": 1, "inside": 3, "above": 1},
        "minutes": {"below": 1, "inside": 3, "above": 1},
    }


def test_estimate_outcomes_skips_an_estimate_without_a_range_or_an_actual() -> None:
    estimates = [
        est("no-range", cost=5.0, minutes=5),
        est("no-actual", cost_low=1, cost_high=2, minutes_low=1, minutes_high=2),
        est("cost-only", cost_low=1, cost_high=2, cost=1.5),
    ]
    assert analysis.estimate_outcomes(estimates) == {
        "cost": {"below": 0, "inside": 1, "above": 0},
        "minutes": {"below": 0, "inside": 0, "above": 0},
    }


def test_estimate_outcomes_of_nothing_is_all_zero() -> None:
    assert analysis.estimate_outcomes([]) == EMPTY_OUTCOMES


def test_outcome_lines_give_the_cost_line_then_the_minutes_line() -> None:
    estimates = [
        est(
            "below", cost_low=10, cost_high=20, cost=5, minutes_low=10, minutes_high=20, minutes=15
        ),
        est("in1", cost_low=10, cost_high=20, cost=15, minutes_low=10, minutes_high=20, minutes=15),
        est("in2", cost_low=10, cost_high=20, cost=20, minutes_low=10, minutes_high=20, minutes=25),
        est(
            "above", cost_low=10, cost_high=20, cost=30, minutes_low=10, minutes_high=20, minutes=2
        ),
    ]
    assert analysis.outcome_lines(estimates) == [
        "cost: 1 below, 2 inside, 1 above",
        "minutes: 1 below, 2 inside, 1 above",
    ]


def test_outcome_lines_of_nothing_are_all_zero() -> None:
    assert analysis.outcome_lines([]) == [
        "cost: 0 below, 0 inside, 0 above",
        "minutes: 0 below, 0 inside, 0 above",
    ]


# --- ranges ----------------------------------------------------------------------


def test_ranges_gives_the_last_estimates_with_a_range_and_an_actual() -> None:
    estimates = [
        est("a", cost_low=1, cost_high=2, cost=1.5),
        est("b", cost_low=2, cost_high=3),
        est("c", cost_low=3, cost_high=4, cost=5.0),
        est("d", cost=1.0),
        est("e", cost_low=5, cost_high=6, cost=5.5),
    ]
    assert analysis.ranges(estimates, "cost", 2) == [("c", 3.0, 4.0, 5.0), ("e", 5.0, 6.0, 5.5)]


def test_ranges_of_minutes_reads_the_minutes_fields() -> None:
    estimates = [
        est("a", minutes_low=60, minutes_high=130, minutes=95, cost=1.0),
        est("b", cost_low=1, cost_high=2, cost=3.0),
    ]
    assert analysis.ranges(estimates, "minutes", 8) == [("a", 60.0, 130.0, 95.0)]


def test_outcome_lines_of_nothing_count_zero_for_both_measures() -> None:
    # Boundary guard (H1): passes today, an empty estimates list is just zero counts.
    assert analysis.outcome_lines([]) == [
        "cost: 0 below, 0 inside, 0 above",
        "minutes: 0 below, 0 inside, 0 above",
    ]


def test_ranges_of_nothing_is_empty() -> None:
    assert analysis.ranges([], "cost", 8) == []
    assert analysis.ranges([est("a", cost_low=1, cost_high=2, cost=1)], "cost", 0) == []
