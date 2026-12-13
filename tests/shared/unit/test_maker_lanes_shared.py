"""The checks of the maker lanes that read the records (ADR-19; area rule, ADR-36 decision 6).

Split from ``tests/tooling/unit/test_maker_lanes.py``: each test compares the guards' lanes
(tooling) with the roster, the profile or the agent files (records), so it lies in
``tests/shared``. The helpers are in ``tests/support/maker_checks.py``, shared with the staying
tests.
"""

import re

from guard_draft import DRAFT_EXCLUDED, DRAFT_FILES, DRAFT_MODES, DRAFT_ROOTS
from guard_makers import CODE_ROOTS, OPS_FILES, OPS_ROOTS, PROTECTED_SCRIPTS, TEST_ROOTS
from support.maker_checks import (
    command_prefix_problems,
    guard_command,
    hooks_of,
    maker_problems,
    makers,
)
from support.team_files import AGENTS, ROOT
from team_lib.repo_map import MAP_PATH, map_keys

ROSTER = ROOT / "docs" / "team" / "roster.md"
LANES = {
    "test-engineer": ("test-write", "test-bash"),
    "software-engineer": ("code-write", "code-bash"),
    "devops-engineer": ("ops-write", "ops-bash"),
    "drafter": ("draft-write", "draft-bash"),
}
CHECK_SCRIPTS = {  # the map's check scripts (ADR-31), compared as a set
    "scripts/check_traceability.py",
    "scripts/run_gates.py",
    "scripts/lane_fingerprint.py",
    "scripts/flow.py",
    "scripts/flow_steps.py",
    "scripts/flow_red.py",
    "scripts/flow_qa.py",
    "scripts/lane_ops.py",
    "scripts/gate_sets.py",
    # core_path is imported by flow, qa_run, architecture_candidates, suite_times, review_diff (D2)
    "scripts/core_path.py",
    "scripts/secret_scan.py",
    "scripts/secret_scan_files.py",
    "scripts/team/team_lib/repo_map.py",
    "scripts/team/team_lib/__init__.py",
}


def paths(key: str) -> set[str]:
    """The paths of a key of the real map, without a trailing slash."""
    keys = map_keys((ROOT / MAP_PATH).read_text(encoding="utf-8"))
    return {path.rstrip("/") for path in keys.get(key, ())}


def test_every_maker_agent_is_fenced() -> None:
    names = makers(ROSTER.read_text(encoding="utf-8"))
    assert sorted(names) == sorted(LANES)
    problems = []
    for name in names:
        text = (AGENTS / f"{name}.md").read_text(encoding="utf-8")
        write_mode, bash_mode = LANES[name]
        problems += maker_problems(name, text, write_mode, bash_mode)
    assert problems == []


def test_each_maker_hook_names_its_own_bash_mode_and_not_the_old_one() -> None:
    for name, (_, bash_mode) in LANES.items():
        text = (AGENTS / f"{name}.md").read_text(encoding="utf-8")
        bash_hooks = [command for matcher, command in hooks_of(text) if matcher == "Bash"]
        assert bash_hooks == [guard_command(bash_mode)], name
        assert "maker-bash" not in text, name


def test_the_lanes_equal_the_map_keys() -> None:
    assert paths("tests") == set(TEST_ROOTS)
    assert paths("source") == set(CODE_ROOTS)
    assert paths("scripts") == set(OPS_ROOTS)
    assert paths("build files") == set(OPS_FILES)


def test_the_guard_scripts_key_equals_the_protected_scripts() -> None:
    guard = (ROOT / "scripts" / "claude_guard.py").read_text(encoding="utf-8")
    imported = {
        f"scripts/{name}.py" for name in re.findall(r"^from (guard_\w+) import", guard, re.M)
    }
    assert {"scripts/claude_guard.py", *imported} <= set(PROTECTED_SCRIPTS)
    assert paths("guard scripts") == set(PROTECTED_SCRIPTS)
    assert all((ROOT / path).is_file() for path in PROTECTED_SCRIPTS)


def test_the_draft_lane_equals_the_map_keys() -> None:
    # ADR-34: the draft roots and files are the map's draft files; the archive is excluded.
    assert paths("draft files") == set(DRAFT_ROOTS + DRAFT_FILES)
    assert paths("archived changes") == set(DRAFT_EXCLUDED)


def test_the_drafter_is_fenced_with_its_own_modes() -> None:
    assert set(DRAFT_MODES) == set(LANES["drafter"])
    text = (AGENTS / "drafter.md").read_text(encoding="utf-8")
    write_mode, bash_mode = LANES["drafter"]
    assert maker_problems("drafter", text, write_mode, bash_mode) == []


def test_the_check_scripts_are_in_the_ops_lane_and_watched() -> None:
    checks = paths("check scripts")
    assert checks == CHECK_SCRIPTS
    assert not checks & set(PROTECTED_SCRIPTS)
    assert checks | {"pyproject.toml"} <= paths("watched at G2")


def test_every_maker_hook_command_starts_with_the_project_guard() -> None:
    for name in LANES:
        text = (AGENTS / f"{name}.md").read_text(encoding="utf-8")
        assert hooks_of(text), name
        assert command_prefix_problems(name, text) == [], name
