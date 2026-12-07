"""Tests of the time chart data: agent minutes, Lead calls and suite times (D3)."""

import pytest

from team_lib import time_analysis


def run(agent: str, change: str, minutes: str) -> dict[str, str]:
    return {
        "run_id": "r",
        "date": "2026-11-25",
        "change": change,
        "agent": agent,
        "minutes": minutes,
    }


def call(change: str, kind: str, seconds: str) -> dict[str, str]:
    return {"call_id": "c", "change": change, "kind": kind, "seconds": seconds}


def test_the_role_groups_are_in_order() -> None:
    assert time_analysis.ROLE_GROUPS == {
        "makers": ("test-engineer", "software-engineer", "devops-engineer"),
        "reviewers": (
            "spec-reviewer",
            "code-reviewer",
            "solution-architect",
            "ux-reviewer",
            "prompt-auditor",
            "subject-matter-expert",
        ),
        "QA engineer": ("qa-engineer",),
    }
    assert list(time_analysis.ROLE_GROUPS) == ["makers", "reviewers", "QA engineer"]


# --- minutes by role -------------------------------------------------------------


def test_minutes_by_role_sums_the_runs_of_the_changes_largest_first() -> None:
    times = [
        run("qa-engineer", "a", "10.00"),
        run("code-reviewer", "a", "4.50"),
        run("qa-engineer", "b", "5.25"),
        run("code-reviewer", "other", "99.00"),
        run("test-engineer", "b", "1.00"),
    ]
    assert time_analysis.minutes_by_role(times, ["a", "b"]) == [
        ("qa-engineer", pytest.approx(15.25)),
        ("code-reviewer", pytest.approx(4.5)),
        ("test-engineer", pytest.approx(1.0)),
    ]


def test_minutes_by_role_of_nothing_is_empty() -> None:
    assert time_analysis.minutes_by_role([], ["a"]) == []
    assert time_analysis.minutes_by_role([run("qa-engineer", "a", "1.00")], []) == []


# --- minutes per change ----------------------------------------------------------


def test_minutes_per_change_stacks_the_roles_for_each_change_of_the_window() -> None:
    times = [
        run("qa-engineer", "a", "10.00"),
        run("code-reviewer", "a", "4.00"),
        run("qa-engineer", "b", "6.00"),
        run("code-reviewer", "outside", "50.00"),
    ]
    roles, stacks = time_analysis.minutes_per_change(times, {"a": 90, "b": 45})
    assert roles == ["qa-engineer", "code-reviewer"]
    assert [label for label, _ in stacks] == ["a (90 min G1-G2)", "b (45 min G1-G2)"]
    assert [values for _, values in stacks] == [
        [pytest.approx(10.0), pytest.approx(4.0)],
        [pytest.approx(6.0), pytest.approx(0.0)],
    ]


def test_minutes_per_change_keeps_a_change_without_runs_as_zeros() -> None:
    roles, stacks = time_analysis.minutes_per_change(
        [run("qa-engineer", "a", "2.00")], {"a": 10, "empty": 20}
    )
    assert roles == ["qa-engineer"]
    assert stacks[1] == ("empty (20 min G1-G2)", [0.0])


def test_minutes_per_change_of_nothing_is_empty() -> None:
    assert time_analysis.minutes_per_change([], {}) == ([], [])


# --- where the time goes ---------------------------------------------------------


def test_where_time_goes_groups_roles_and_adds_the_lead_calls_largest_first() -> None:
    times = [
        run("software-engineer", "a", "30.00"),
        run("devops-engineer", "a", "12.00"),
        run("code-reviewer", "a", "8.00"),
        run("prompt-auditor", "a", "1.00"),
        run("qa-engineer", "a", "5.00"),
        run("Explore", "a", "2.00"),
        run("unknown", "a", "0.50"),
        run("code-reviewer", "outside", "500.00"),
    ]
    calls = [
        call("a", "gates", "600.0"),
        call("a", "gates", "60.0"),
        call("a", "qa pass", "120.0"),
        call("a", "fixes", "60.0"),
        call("a", "commit", "900.0"),
        call("outside", "gates", "9999.0"),
    ]
    assert time_analysis.where_time_goes(times, calls, ["a"]) == [
        ("makers", pytest.approx(42.0)),
        ("gate runs", pytest.approx(11.0)),
        ("reviewers", pytest.approx(9.0)),
        ("QA engineer", pytest.approx(5.0)),
        ("QA passes and fixes runs", pytest.approx(3.0)),
        ("other agents", pytest.approx(2.5)),
    ]


def test_where_time_goes_counts_qa_pack_calls_in_the_qa_group() -> None:
    calls = [
        call("a", "qa pass", "60.0"),
        call("a", "qa pack", "120.0"),
        call("a", "fixes", "60.0"),
        call("outside", "qa pack", "9999.0"),
    ]
    result = dict(time_analysis.where_time_goes([], calls, ["a"]))
    assert result["QA passes and fixes runs"] == pytest.approx(4.0)


def test_where_time_goes_counts_calls_without_seconds_as_zero() -> None:
    result = dict(
        time_analysis.where_time_goes(
            [], [call("a", "gates", ""), call("a", "gates", "120.0")], ["a"]
        )
    )
    assert result["gate runs"] == pytest.approx(2.0)


def test_where_time_goes_of_nothing_has_no_minutes() -> None:
    assert sum(value for _, value in time_analysis.where_time_goes([], [], ["a"])) == 0


# --- suite times -----------------------------------------------------------------


def timing(test: str, layer: str, area: str, seconds: str) -> dict[str, str]:
    return {"test": test, "layer": layer, "area": area, "seconds": seconds}


TESTS = [
    timing("tests/unit/a.py::t1", "unit", "unit/x", "1.500"),
    timing("tests/unit/a.py::t2", "unit", "unit/x", "0.500"),
    timing("tests/unit/b.py::t3", "unit", "unit/y", "3.000"),
    timing("tests/features/f.py::t4", "features", "features/f", "2.250"),
    timing("tests/e2e/e.py::t5", "e2e", "e2e/e", "0.100"),
]


def test_test_time_by_layer_sums_the_seconds_largest_first() -> None:
    assert time_analysis.test_time_by(TESTS, "layer", 10) == [
        ("unit", pytest.approx(5.0)),
        ("features", pytest.approx(2.25)),
        ("e2e", pytest.approx(0.1)),
    ]


def test_test_time_by_area_keeps_only_the_top_largest() -> None:
    assert time_analysis.test_time_by(TESTS, "area", 2) == [
        ("unit/y", pytest.approx(3.0)),
        ("features/f", pytest.approx(2.25)),
    ]


def test_test_time_by_of_nothing_is_empty() -> None:
    assert time_analysis.test_time_by([], "layer", 5) == []


def test_slowest_gives_the_top_rows_by_seconds_labelled_by_the_field() -> None:
    assert time_analysis.slowest(TESTS, "test", 3) == [
        ("tests/unit/b.py::t3", pytest.approx(3.0)),
        ("tests/features/f.py::t4", pytest.approx(2.25)),
        ("tests/unit/a.py::t1", pytest.approx(1.5)),
    ]


def test_slowest_labels_qa_scenarios_by_id() -> None:
    rows = [
        {"id": "S1", "title": "one", "areas": "list", "seconds": "4.00", "outcome": "pass"},
        {"id": "S2", "title": "two", "areas": "list", "seconds": "9.50", "outcome": "pass"},
    ]
    assert time_analysis.slowest(rows, "id", 1) == [("S2", pytest.approx(9.5))]


def test_slowest_of_nothing_is_empty() -> None:
    assert time_analysis.slowest([], "test", 3) == []


def qa(scenario: str, areas: str, seconds: str) -> dict[str, str]:
    return {
        "id": scenario,
        "title": scenario,
        "areas": areas,
        "seconds": seconds,
        "outcome": "pass",
    }


def test_qa_time_by_area_counts_a_scenario_in_each_of_its_areas_and_none_without() -> None:
    rows = [
        qa("S1", "add list", "10.00"),
        qa("S2", "list", "5.00"),
        qa("S3", "", "7.00"),
        qa("S4", "add", "1.00"),
    ]
    assert time_analysis.qa_time_by_area(rows, 10) == [
        ("list", pytest.approx(15.0)),
        ("add", pytest.approx(11.0)),
        ("none", pytest.approx(7.0)),
    ]


def test_qa_time_by_area_keeps_only_the_top_largest() -> None:
    rows = [qa("S1", "a", "1.00"), qa("S2", "b", "3.00"), qa("S3", "c", "2.00")]
    assert time_analysis.qa_time_by_area(rows, 2) == [
        ("b", pytest.approx(3.0)),
        ("c", pytest.approx(2.0)),
    ]


def test_qa_time_by_area_of_nothing_is_empty() -> None:
    assert time_analysis.qa_time_by_area([], 5) == []
