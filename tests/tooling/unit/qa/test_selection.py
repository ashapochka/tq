"""Tests of choosing which scenarios to run for a set of changed files."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from qa_lib.model import Scenario
from qa_lib.selection import (
    Areas,
    SelectionError,
    select,
    select_pack,
)
from qa_lib.slow_set import slow_set, slow_set_problems
from qa_lib.transcript import parse_scenarios


def make(id: str, *tags: str) -> Scenario:
    return Scenario(id, "t", list(tags), "t.md", 1)


AREAS = Areas(
    paths={
        "src/tq/storage/**": ["storage"],
        "src/tq/cli/**": ["cli"],
        "src/tq/render.py": ["list", "add"],
        "tests/**": [],
        "README.md": [],
        "openspec/changes/archive/**": [],
    },
    capabilities={"task-list": ["list"], "task-removal": ["rm", "restore"]},
    always=["smoke"],
    widen={"storage": ["upgrade", "concurrency"]},
)
SCENARIOS = [
    make("QA-001", "smoke", "add"),
    make("QA-002", "list"),
    make("QA-003", "storage"),
    make("QA-004", "upgrade"),
    make("QA-005", "concurrency"),
    make("QA-006", "cli"),
    make("QA-007", "rm"),
    make("QA-008", "restore", "rm"),
]


def ids(paths: list[str]) -> list[str]:
    return select(paths, SCENARIOS, AREAS).ids


def test_a_storage_change_selects_storage_upgrade_concurrency_and_smoke() -> None:
    assert ids(["src/tq/storage/rows.py"]) == ["QA-001", "QA-003", "QA-004", "QA-005"]


def test_a_nested_path_matches_a_double_star_glob() -> None:
    assert "QA-006" in ids(["src/tq/cli/sub/deep.py"])


def test_a_cli_change_selects_cli_and_smoke_only() -> None:
    assert ids(["src/tq/cli/parsers.py"]) == ["QA-001", "QA-006"]


def test_a_file_mapped_to_several_areas_selects_all_of_them() -> None:
    assert ids(["src/tq/render.py"]) == ["QA-001", "QA-002"]


def test_tests_docs_and_archives_select_smoke_only() -> None:
    assert ids(["tests/unit/test_x.py", "README.md", "openspec/changes/archive/x/tasks.md"]) == [
        "QA-001"
    ]


def test_a_spec_change_selects_the_capability_areas() -> None:
    assert ids(["openspec/specs/task-removal/spec.md"]) == ["QA-001", "QA-007", "QA-008"]
    assert ids(["openspec/changes/some-change/specs/task-list/spec.md"]) == ["QA-001", "QA-002"]


def test_several_changes_combine_without_duplicates() -> None:
    assert ids(
        ["src/tq/cli/parsers.py", "src/tq/cli/__init__.py", "openspec/specs/task-list/spec.md"]
    ) == [
        "QA-001",
        "QA-002",
        "QA-006",
    ]


def test_a_file_nobody_mapped_selects_everything() -> None:
    selection = select(["weird/new-thing.txt"], SCENARIOS, AREAS)
    assert selection.ids == [s.id for s in SCENARIOS]
    assert any("weird/new-thing.txt" in reason for reason in selection.reasons)


def test_no_changes_still_run_the_smoke_set() -> None:
    assert ids([]) == ["QA-001"]


def test_every_selected_scenario_has_a_reason() -> None:
    selection = select(["src/tq/storage/rows.py"], SCENARIOS, AREAS)
    assert selection.reasons
    assert all(isinstance(reason, str) and reason for reason in selection.reasons)


def test_a_malformed_areas_file_is_refused(tmp_path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('{"paths": []}')
    with pytest.raises(SelectionError, match="paths"):
        Areas.load(bad)


GOOD_AREAS = {"paths": {"a/**": ["a"]}, "capabilities": {"cap": ["a"]}, "widen": {}, "always": []}


def write_areas(tmp_path: Path, data: object) -> Path:
    path = tmp_path / "areas.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_areas_load_from_a_well_formed_file(tmp_path: Path) -> None:
    areas = Areas.load(write_areas(tmp_path, {**GOOD_AREAS, "always": ["smoke"]}))
    assert areas.always == ["smoke"]
    assert areas.paths == {"a/**": ["a"]}


def test_an_areas_file_that_is_not_an_object_is_refused(tmp_path: Path) -> None:
    path = write_areas(tmp_path, ["paths"])
    with pytest.raises(SelectionError, match=r"areas\.json: must be a JSON object"):
        Areas.load(path)


def test_an_always_section_that_is_not_a_list_is_refused(tmp_path: Path) -> None:
    path = write_areas(tmp_path, {**GOOD_AREAS, "always": "smoke"})
    with pytest.raises(SelectionError, match=r"areas\.json: 'always' must be a list"):
        Areas.load(path)


# --- the slow set -----------------------------------------------------------------------------

LEFT_OUT = "slow set left out: QA-002, QA-004 (no change selects real-clock)"
RAN = "slow set run: QA-002, QA-004 (a change selects real-clock)"
PACK = "every scenario outside the slow set"
SLOW_AREAS = replace(
    AREAS,
    paths={
        **AREAS.paths,
        "src/tq/clock.py": ["real-clock"],
        "src/tq/both.py": ["cli", "real-clock"],
    },
    slow=["real-clock"],
)
SLOW_SCENARIOS = [
    make("QA-001", "smoke", "add"),
    make("QA-002", "real-clock"),
    make("QA-003", "cli"),
    make("QA-004", "smoke", "real-clock"),
]


def test_areas_have_no_slow_area_unless_the_file_names_one(tmp_path: Path) -> None:
    assert AREAS.slow == []
    assert Areas.load(write_areas(tmp_path, GOOD_AREAS)).slow == []


def test_areas_load_the_slow_areas_of_the_file(tmp_path: Path) -> None:
    areas = Areas.load(write_areas(tmp_path, {**GOOD_AREAS, "slow": ["real-clock"]}))
    assert areas.slow == ["real-clock"]


def test_a_slow_section_that_is_not_a_list_is_refused(tmp_path: Path) -> None:
    path = write_areas(tmp_path, {**GOOD_AREAS, "slow": "real-clock"})
    with pytest.raises(SelectionError, match=r"areas\.json: 'slow' must be a list"):
        Areas.load(path)


def test_a_slow_scenario_is_not_selected_by_the_always_tag() -> None:
    selection = select(["tests/x.py"], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001"]  # QA-004 carries smoke too, and stays out


def test_a_slow_scenario_is_not_selected_by_its_other_tags() -> None:
    selection = select(["src/tq/cli/x.py"], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001", "QA-003"]


def test_a_file_that_maps_to_the_slow_area_selects_the_slow_scenarios() -> None:
    selection = select(["src/tq/clock.py"], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001", "QA-002", "QA-004"]
    assert not any(reason.startswith("slow set left out") for reason in selection.reasons)


def test_select_names_the_slow_scenarios_it_leaves_out() -> None:
    selection = select(["tests/x.py"], SLOW_SCENARIOS, SLOW_AREAS)
    assert LEFT_OUT in selection.reasons


def test_the_left_out_reason_joins_the_slow_areas() -> None:
    areas = replace(AREAS, slow=["real-clock", "wait"])
    scenarios = [make("QA-010", "real-clock"), make("QA-011", "wait"), make("QA-012", "smoke")]
    reasons = select(["tests/x.py"], scenarios, areas).reasons
    assert "slow set left out: QA-010, QA-011 (no change selects real-clock, wait)" in reasons


def test_the_run_everything_fallback_runs_the_slow_scenarios_and_names_no_left_out() -> None:
    selection = select(["PLAN.md"], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001", "QA-002", "QA-003", "QA-004"]
    assert selection.reasons == ["PLAN.md is not in areas.json: running everything"]


def test_select_adds_no_reason_when_nothing_is_slow() -> None:
    selection = select(["tests/x.py"], SCENARIOS, AREAS)
    assert not any("slow set" in reason for reason in selection.reasons)


def test_slow_set_lists_the_slow_scenarios_in_file_order() -> None:
    assert slow_set(SLOW_SCENARIOS, SLOW_AREAS) == ["QA-002", "QA-004"]
    assert slow_set(SLOW_SCENARIOS, AREAS) == []


def test_the_pack_is_every_scenario_outside_the_slow_set_and_says_what_it_left_out() -> None:
    selection = select_pack(["tests/x.py"], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001", "QA-003"]
    assert selection.reasons == [PACK, LEFT_OUT]


def test_the_pack_does_not_run_the_slow_set_for_a_file_that_selects_other_areas_only() -> None:
    selection = select_pack(["src/tq/cli/x.py"], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001", "QA-003"]
    assert selection.reasons == [PACK, LEFT_OUT]


def test_the_pack_runs_the_slow_set_when_a_file_selects_the_slow_area() -> None:
    selection = select_pack(["src/tq/clock.py"], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001", "QA-002", "QA-003", "QA-004"]
    assert selection.reasons == [PACK, RAN]


def test_the_pack_after_the_fallback_runs_everything_with_the_fallback_reason() -> None:
    selection = select_pack(["PLAN.md"], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001", "QA-002", "QA-003", "QA-004"]
    assert selection.reasons == [PACK, "PLAN.md is not in areas.json: running everything"]


def test_the_pack_with_no_slow_scenario_has_only_its_first_reason() -> None:
    selection = select_pack(["tests/x.py"], SCENARIOS, SLOW_AREAS)
    assert selection.ids == [s.id for s in SCENARIOS]
    assert selection.reasons == [PACK]


def test_the_pack_of_an_unmapped_path_with_no_slow_scenario_has_only_its_first_reason() -> None:
    selection = select_pack(["PLAN.md"], SCENARIOS, SLOW_AREAS)
    assert selection.reasons == [PACK]


def test_the_pack_without_changes_leaves_the_slow_set_out() -> None:
    selection = select_pack([], SLOW_SCENARIOS, SLOW_AREAS)
    assert selection.ids == ["QA-001", "QA-003"]
    assert selection.reasons == [PACK, LEFT_OUT]


# --- the problems of the slow set -------------------------------------------------------------


USE_ADVANCE = "use @advance, or a lock of 10 seconds or less"


def parsed(text: str) -> list[Scenario]:
    return parse_scenarios(text, "t.md")


def test_an_advance_in_a_slow_scenario_is_a_problem_at_the_line_of_its_first_command() -> None:
    scenarios = parsed(
        "## QA-127 Watch [real-clock]\n$ tq a\n@advance 62\n$ tq b\n@advance 5\n$ tq c\n"
    )
    assert slow_set_problems(scenarios, SLOW_AREAS) == [
        "QA-127: @advance in a slow scenario (line 4); the slow set runs on the real clock"
    ]


def test_an_advance_outside_the_slow_set_is_not_a_problem() -> None:
    scenarios = parsed("## QA-128 Fast [list]\n@advance 62\n$ tq a\n")
    assert slow_set_problems(scenarios, SLOW_AREAS) == []


def test_a_long_lock_outside_the_slow_set_is_a_problem_for_each_such_command() -> None:
    text = "## QA-129 Fast [list]\n@lock 62\n$ tq a\n@lock 10.5\n$ tq b\n@lock 10\n$ tq c\n"
    assert slow_set_problems(parsed(text), SLOW_AREAS) == [
        f"QA-129: @lock 62 outside the slow set (line 3); {USE_ADVANCE}",
        f"QA-129: @lock 10.5 outside the slow set (line 5); {USE_ADVANCE}",
    ]


def test_a_lock_of_ten_seconds_or_less_outside_the_slow_set_is_not_a_problem() -> None:
    scenarios = parsed("## QA-130 Fast [list]\n@lock 10\n$ tq a\n@lock 0.5\n$ tq b\n")
    assert slow_set_problems(scenarios, SLOW_AREAS) == []


def test_a_long_lock_in_the_slow_set_is_not_a_problem() -> None:
    scenarios = parsed("## QA-131 Slow [real-clock]\n@lock 62\n$ tq a\n")
    assert slow_set_problems(scenarios, SLOW_AREAS) == []


def test_the_problems_come_in_scenario_order() -> None:
    text = (
        "## QA-140 Slow [real-clock]\n@advance 1\n$ tq a\n## QA-141 Fast [list]\n@lock 20\n$ tq b\n"
    )
    found = slow_set_problems(parsed(text), SLOW_AREAS)
    assert [problem.split(":")[0] for problem in found] == ["QA-140", "QA-141"]


def test_without_a_slow_area_a_long_lock_is_a_problem_everywhere() -> None:
    scenarios = parsed("## QA-132 Any [real-clock]\n@lock 62\n$ tq a\n")
    assert slow_set_problems(scenarios, AREAS) == [
        f"QA-132: @lock 62 outside the slow set (line 3); {USE_ADVANCE}"
    ]


def test_a_clock_in_a_slow_scenario_is_a_problem_at_the_line_of_its_first_pinned_command() -> None:
    """ADR-43 (qa-exact-clock) D5: a slow scenario with only a @clock is refused."""
    scenarios = parsed(
        "## QA-150 Pinned [real-clock]\n$ tq a\n@clock 2026-11-24 09:00\n$ tq b\n$ tq c\n"
    )
    assert slow_set_problems(scenarios, SLOW_AREAS) == [
        "QA-150: @clock in a slow scenario (line 4); the slow set runs on the real clock"
    ]


def test_a_clock_and_an_advance_in_a_slow_scenario_are_reported_once_each_advance_first() -> None:
    text = "## QA-151 Both [real-clock]\n@advance 5\n$ tq a\n@clock 2026-11-24 09:00\n$ tq b\n"
    assert slow_set_problems(parsed(text), SLOW_AREAS) == [
        "QA-151: @advance in a slow scenario (line 3); the slow set runs on the real clock",
        "QA-151: @clock in a slow scenario (line 5); the slow set runs on the real clock",
    ]


def test_a_clock_outside_the_slow_set_is_not_a_problem() -> None:
    scenarios = parsed("## QA-152 Fast [list]\n@clock 2026-11-24 09:00\n$ tq a\n")
    assert slow_set_problems(scenarios, SLOW_AREAS) == []
