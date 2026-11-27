"""Tests of choosing which scenarios to run for a set of changed files."""

import json
from pathlib import Path

import pytest

from qa_lib.selection import Areas, SelectionError, select
from qa_lib.transcript import Scenario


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


def test_areas_load_from_json_and_reject_a_malformed_file(tmp_path) -> None:
    good = tmp_path / "areas.json"
    good.write_text(
        '{"paths": {"a/**": ["x"]}, "capabilities": {}, "always": ["smoke"], "widen": {}}'
    )
    assert Areas.load(good).paths == {"a/**": ["x"]}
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
