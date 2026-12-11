"""Tests of the drafter's lane (ADR-34, D2): where it may write, which commands it may run."""

from pathlib import Path

import pytest

import guard_draft
from guard_draft import (
    DRAFT_COMMANDS,
    DRAFT_EXCLUDED,
    DRAFT_FILES,
    DRAFT_MODES,
    DRAFT_REASONS,
    DRAFT_ROOTS,
    draft_allows,
    draft_command_allowed,
    draft_path_allowed,
)
from guard_search import SEARCH_REASON
from support.hook_payloads import PROJECT

AGENT_COSTS = "uv run python scripts/team/agent_costs.py"


def path_ok(relative: str, project: Path = PROJECT) -> bool:
    return draft_path_allowed(str(project / relative), project)


# --- the constants ------------------------------------------------------------------


def test_the_constants() -> None:
    assert DRAFT_MODES == ("draft-write", "draft-bash")
    assert DRAFT_ROOTS == ("openspec/changes",)
    assert DRAFT_EXCLUDED == ("openspec/changes/archive",)
    assert DRAFT_FILES == (
        "BACKLOG.md",
        "PLAN.md",
        "docs/team/estimates.md",
        "records/team/retro-log.md",
    )


def test_the_reasons_word_for_word() -> None:
    assert DRAFT_COMMANDS == (
        "uv run python scripts/team/agent_costs.py with report, work, kpis, measures or bias "
        "(never harvest), or openspec list, openspec show or openspec validate"
    )
    assert DRAFT_REASONS["draft-write"] == (
        "The drafter may only write files under openspec/changes/ (never "
        "openspec/changes/archive/), BACKLOG.md, PLAN.md, docs/team/estimates.md and "
        "records/team/retro-log.md."
    )
    assert DRAFT_REASONS["draft-bash"] == (
        "The drafter may only run read-only git, uv run python scripts/team/agent_costs.py with "
        "report, work, kpis, measures or bias (never harvest), or openspec list, openspec show or "
        "openspec validate, each with only its allowed options, as one plain command without "
        f"shell operators; or {SEARCH_REASON}."
    )
    assert set(DRAFT_REASONS) == set(DRAFT_MODES)


def test_the_module_is_within_the_size_limit() -> None:
    lines = Path(guard_draft.__file__).read_text(encoding="utf-8").splitlines()
    assert len(lines) <= 200


# --- writes -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "relative",
    [
        "openspec/changes/my-change/proposal.md",
        "openspec/changes/my-change/specs/new-area/spec.md",
        "BACKLOG.md",
        "PLAN.md",
        "docs/team/estimates.md",
        "records/team/retro-log.md",
    ],
)
def test_the_drafter_may_write_its_files(relative: str) -> None:
    assert path_ok(relative), relative


@pytest.mark.parametrize(
    "relative",
    [
        "openspec/changes/archive/2026-01-01-x/proposal.md",
        "openspec/changes/archive/x.md",
        "openspec/changes/archive",
        "openspec/changes",
        "openspec/specs/x/spec.md",
        "README.md",
        "scripts/x.py",
        "tests/x.py",
        "src/tq/x.py",
        ".claude/settings.json",
        "docs/team/roster.md",
        "BACKLOG.md.bak",
    ],
)
def test_the_drafter_may_not_write_elsewhere(relative: str) -> None:
    assert not path_ok(relative), relative


def test_a_path_through_dotdot_is_judged_by_where_it_leads() -> None:
    assert not path_ok("openspec/changes/x/../../specs/a.md")
    assert not path_ok("openspec/changes/x/../archive/a.md")
    assert not path_ok("openspec/changes/../../outside.md")
    assert path_ok("openspec/changes/x/../y/a.md")


@pytest.mark.parametrize("value", ["BACKLOG.md", "openspec/changes/x/a.md", None, 5, ["/x"], ""])
def test_a_relative_or_non_string_path_is_denied(value: object) -> None:
    assert not draft_path_allowed(value, PROJECT)


def test_a_symlink_into_the_archive_or_out_of_the_lane_is_denied(tmp_path: Path) -> None:
    project = tmp_path / "p"
    changes = project / "openspec" / "changes"
    (changes / "archive" / "old").mkdir(parents=True)
    (changes / "live").mkdir()
    (project / "src" / "tq").mkdir(parents=True)
    (changes / "live" / "into-archive").symlink_to(changes / "archive" / "old")
    (changes / "live" / "out").symlink_to(project / "src" / "tq")
    assert not draft_path_allowed(str(changes / "live" / "into-archive" / "a.md"), project)
    assert not draft_path_allowed(str(changes / "live" / "out" / "a.py"), project)
    assert draft_path_allowed(str(changes / "live" / "a.md"), project)


def test_a_symlinked_draft_file_that_leads_out_is_denied(tmp_path: Path) -> None:
    project = tmp_path / "p"
    project.mkdir()
    (project / "src").mkdir()
    (project / "PLAN.md").symlink_to(project / "src" / "x.py")
    assert not draft_path_allowed(str(project / "PLAN.md"), project)


def test_draft_allows_routes_the_write_mode_to_the_path_check() -> None:
    assert draft_allows("draft-write", {"file_path": str(PROJECT / "PLAN.md")}, PROJECT)
    assert not draft_allows("draft-write", {"file_path": str(PROJECT / "README.md")}, PROJECT)
    assert not draft_allows("draft-write", {}, PROJECT)


def test_draft_allows_routes_the_bash_mode_to_the_command_check() -> None:
    assert draft_allows("draft-bash", {"command": "git status"}, PROJECT)
    assert not draft_allows("draft-bash", {"command": "rm -rf x"}, PROJECT)
    assert not draft_allows("draft-bash", {}, PROJECT)


def test_draft_allows_denies_another_mode() -> None:
    assert not draft_allows("test-write", {"file_path": str(PROJECT / "PLAN.md")}, PROJECT)
    assert not draft_allows("nonsense", {"command": "git status"}, PROJECT)


# --- commands -----------------------------------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "git status --short",
        "git diff HEAD",
        "git log --oneline -3",
        "git show --stat HEAD",
        "grep -rn 'a|b' openspec",
        "ls records/team",
        f"{AGENT_COSTS} report",
        f"{AGENT_COSTS} report --change add-x --run 3 --since 2026-12-01",
        f"{AGENT_COSTS} work --change add-x --item B-1",
        f"{AGENT_COSTS} kpis --g1 2026-12-01 --g2 2026-12-02",
        f"{AGENT_COSTS} measures --since 2026-12-01",
        f"{AGENT_COSTS} measures --session abc123",
        f"{AGENT_COSTS} bias",
        "openspec list",
        "openspec list --specs --json",
        "openspec list --changes --archived --all --sort name",
        "openspec show my-change",
        "openspec show my-change --json --type change --no-interactive",
        "openspec show my-change --deltas-only --requirements-only --diff",
        "openspec show spec-x --requirements --no-scenarios -r --requirement 1",
        "openspec validate my-change",
        "openspec validate --all --strict --json",
        "openspec validate --changes --specs --archived --report --type change",
        "openspec validate --concurrency 2 --no-interactive",
        "rtk git status --short",
        "rtk bypass git status --short",
        "rtk grep -rn 'a|b' openspec",
        "rtk bypass openspec list --specs --json",
        f"rtk {AGENT_COSTS} report",
        f"rtk bypass {AGENT_COSTS} bias",
    ],
)
def test_the_drafter_may_run_these_commands(command: str) -> None:
    assert draft_command_allowed(command), command


@pytest.mark.parametrize(
    "command",
    [
        f"{AGENT_COSTS} harvest",
        f"{AGENT_COSTS}",
        f"{AGENT_COSTS} report --repo /tmp/x",
        f"{AGENT_COSTS} measures --home /tmp/x",
        f"{AGENT_COSTS} report --out x",
        f"{AGENT_COSTS} bias --estimates /tmp/x",
        "openspec archive my-change",
        "openspec show my-change --store x",
        "openspec list --store x",
        "openspec validate --all --store x",
        "openspec",
        "openspec init",
        f"{AGENT_COSTS} report | head",
        f"{AGENT_COSTS} report && rm x",
        "openspec list && rm x",
        "openspec list > out",
        "git status && rm x",
        "git commit -m x",
        "git diff --output=/tmp/x",
        "mv a b",
        "git mv a b",
        "rm BACKLOG.md",
        "git rm PLAN.md",
        "uv run python scripts/run_gates.py",
        "uv run pytest",
        "uv run ruff format",
        "tq list",
        "curl https://example.com",
        "sed -i s/a/b/ PLAN.md",
        "grep a | head",
        "git log 'unclosed",
        "",
        "rtk recall foo",
        "rtk proxy git status",
        "rtk",
        "rtk bypass",
        "rtk rtk git status",
        "rtk bypass rtk git status",
        "echo rtk git status",
        "RTK git status",
        "rtk git status | tail -5",
        "rtk bypass git commit -m x",
        "rtk sed -i s/a/b/ PLAN.md",
        "rtk grep -rn x qa --pre=rm",
        "rtk grep x tests --hostname-bin=sh",
        "git rtk status",
        "rtkgit status",
    ],
)
def test_the_drafter_may_not_run_these_commands(command: str) -> None:
    assert not draft_command_allowed(command), command


def test_the_drafter_may_run_rtk_after_uv_run() -> None:
    command = "uv run rtk python scripts/team/agent_costs.py report"
    assert draft_command_allowed(command), command


@pytest.mark.parametrize(
    "command",
    [
        "uv run rtk",
        "uv run rtk recall foo",
        "uv run rtk rtk python scripts/team/agent_costs.py report",
        "uv run rtk pytest tests | tail -5",
        "rtk uv run rtk python scripts/team/agent_costs.py report",
        "uv run rtk pytest",
    ],
)
def test_the_drafter_may_not_run_rtk_after_uv_run(command: str) -> None:
    assert not draft_command_allowed(command), command


@pytest.mark.parametrize("command", [None, 5, ["git", "status"]])
def test_a_command_that_is_not_a_string_is_denied(command: object) -> None:
    assert not draft_command_allowed(command)
