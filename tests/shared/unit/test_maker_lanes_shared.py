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
    profile_paths,
)
from support.team_files import AGENTS, ROOT

PROFILE = ROOT / "docs" / "team" / "profile.md"
ROSTER = ROOT / "docs" / "team" / "roster.md"
LANES = {
    "test-engineer": ("test-write", "test-bash"),
    "software-engineer": ("code-write", "code-bash"),
    "devops-engineer": ("ops-write", "ops-bash"),
    "drafter": ("draft-write", "draft-bash"),
}
CHECK_SCRIPTS = [  # design D1, in order
    "scripts/check_traceability.py",
    "scripts/run_gates.py",
    "scripts/lane_fingerprint.py",
    "scripts/flow.py",
    "scripts/flow_steps.py",
    "scripts/flow_red.py",
    "scripts/flow_qa.py",
    "scripts/lane_ops.py",
    "scripts/gate_sets.py",
]


def profile_line(label: str) -> list[str]:
    """The backticked words of the profile's Paths entry that starts with ``- label``."""
    text = PROFILE.read_text(encoding="utf-8").split("## Paths", 1)[1].split("\n## ", 1)[0]
    lines = [line for line in text.splitlines() if line.startswith(f"- {label}")]
    return re.findall(r"`([^`]+)`", lines[0]) if lines else []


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


def test_the_lanes_equal_the_profile_paths() -> None:
    # D1, D7 (Profile): tests; source; scripts and the build files line.
    paths = profile_paths(PROFILE.read_text(encoding="utf-8"))
    assert (paths["tests"],) == TEST_ROOTS
    assert (paths["source"],) == CODE_ROOTS
    assert (paths["scripts"],) == OPS_ROOTS
    assert tuple(profile_line("build files")) == OPS_FILES


def test_the_guard_scripts_line_equals_the_protected_scripts_in_order() -> None:
    guard = (ROOT / "scripts" / "claude_guard.py").read_text(encoding="utf-8")
    imported = {
        f"scripts/{name}.py" for name in re.findall(r"^from (guard_\w+) import", guard, re.M)
    }
    assert {"scripts/claude_guard.py", *imported} <= set(PROTECTED_SCRIPTS)
    assert profile_line("guard scripts (outside every maker's lane)") == list(PROTECTED_SCRIPTS)
    assert all((ROOT / path).is_file() for path in PROTECTED_SCRIPTS)


def test_the_draft_lane_equals_the_profile_paths() -> None:
    # ADR-34, D3: the draft roots and files are the profile's five paths; the archive is excluded.
    paths = profile_paths(PROFILE.read_text(encoding="utf-8"))
    wanted = {
        paths[role]
        for role in ("changes in progress", "backlog", "work plan", "estimates record", "retro log")
    }
    assert set(DRAFT_ROOTS + DRAFT_FILES) == wanted
    assert (paths["archived changes"],) == DRAFT_EXCLUDED


def test_the_draft_guard_is_the_last_guard_script_in_the_profile() -> None:
    line = profile_line("guard scripts (outside every maker's lane)")
    assert line[-1] == "scripts/guard_draft.py"
    assert tuple(line) == PROTECTED_SCRIPTS


def test_the_drafter_is_fenced_with_its_own_modes() -> None:
    assert set(DRAFT_MODES) == set(LANES["drafter"])
    text = (AGENTS / "drafter.md").read_text(encoding="utf-8")
    write_mode, bash_mode = LANES["drafter"]
    assert maker_problems("drafter", text, write_mode, bash_mode) == []


def test_the_check_scripts_are_in_the_ops_lane_and_watched() -> None:
    checks = profile_line("check scripts (in the devops engineer's lane, watched at G2)")
    assert checks == CHECK_SCRIPTS
    assert not set(checks) & set(PROTECTED_SCRIPTS)
    watched = profile_line("watched at G2")
    assert set(checks) | {"pyproject.toml"} <= set(watched)


def test_every_maker_hook_command_starts_with_the_project_guard() -> None:
    for name in LANES:
        text = (AGENTS / f"{name}.md").read_text(encoding="utf-8")
        assert hooks_of(text), name
        assert command_prefix_problems(name, text) == [], name
