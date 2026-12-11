"""Decide what the drafter's hooks allow: the draft lane and its read-only commands (ADR-34).

The drafter writes only the change folders under ``openspec/changes/`` (never the archive),
the backlog, the plan, the estimates record and the retro log. Its shell runs only read-only
git, one read-only search, the agent costs script's read-only reports and three read-only
``openspec`` actions, each with only its listed options. A guard script: only the Lead edits
it. The roots are written here, not read from the map; a test keeps them equal (ADR-17, ADR-37).
"""

from __future__ import annotations

import shlex
from pathlib import Path

from guard_search import SEARCH_REASON, is_read_only_search
from guard_shell import SHELL_OPERATORS, is_read_only_git, without_rtk

DRAFT_MODES = ("draft-write", "draft-bash")
DRAFT_ROOTS = ("openspec/changes",)
DRAFT_EXCLUDED = ("openspec/changes/archive",)
DRAFT_FILES = ("BACKLOG.md", "PLAN.md", "docs/team/estimates.md", "records/team/retro-log.md")
DRAFT_COMMANDS = (
    "uv run python scripts/team/agent_costs.py with report, work, kpis, measures or bias "
    "(never harvest), or openspec list, openspec show or openspec validate"
)
DRAFT_REASONS = {
    "draft-write": (
        "The drafter may only write files under openspec/changes/ (never "
        "openspec/changes/archive/), BACKLOG.md, PLAN.md, docs/team/estimates.md and "
        "records/team/retro-log.md."
    ),
    "draft-bash": (
        f"The drafter may only run read-only git, {DRAFT_COMMANDS}, each with only its "
        f"allowed options, as one plain command without shell operators; or {SEARCH_REASON}."
    ),
}

_AGENT_COSTS = ("uv", "run", "python", "scripts/team/agent_costs.py")
_AGENT_COSTS_OPTIONS = frozenset(
    {"--change", "--run", "--since", "--item", "--g1", "--g2", "--session"}
)
# Each command the drafter may run: its leading words, and the options it may take.
_FORMS: dict[tuple[str, ...], frozenset[str]] = {
    (*_AGENT_COSTS, "report"): _AGENT_COSTS_OPTIONS,
    (*_AGENT_COSTS, "work"): _AGENT_COSTS_OPTIONS,
    (*_AGENT_COSTS, "kpis"): _AGENT_COSTS_OPTIONS,
    (*_AGENT_COSTS, "measures"): _AGENT_COSTS_OPTIONS,
    (*_AGENT_COSTS, "bias"): _AGENT_COSTS_OPTIONS,
    ("openspec", "list"): frozenset(
        {"--specs", "--changes", "--archived", "--all", "--sort", "--json"}
    ),
    ("openspec", "show"): frozenset(
        {
            "--json",
            "--type",
            "--no-interactive",
            "--deltas-only",
            "--requirements-only",
            "--diff",
            "--requirements",
            "--no-scenarios",
            "-r",
            "--requirement",
        }
    ),
    ("openspec", "validate"): frozenset(
        {
            "--all",
            "--changes",
            "--specs",
            "--archived",
            "--strict",
            "--json",
            "--report",
            "--type",
            "--concurrency",
            "--no-interactive",
        }
    ),
}


def draft_allows(mode: str, tool_input: dict[str, object], project: Path) -> bool:
    """Say whether a drafter hook allows this tool call.

    Args:
        mode: ``draft-write`` or ``draft-bash``; any other mode is denied.
        tool_input: The hook input's ``tool_input``.
        project: The project directory.
    """
    if mode == "draft-write":
        return draft_path_allowed(tool_input.get("file_path"), project)
    if mode == "draft-bash":
        return draft_command_allowed(tool_input.get("command"))
    return False


def draft_path_allowed(file_path: object, project: Path) -> bool:
    """True if the real path is a draft file, or a file inside a draft root but not inside
    an excluded folder. ``..`` and symlinks count by where they lead."""
    if not isinstance(file_path, str) or not Path(file_path).is_absolute():
        return False
    target = Path(file_path).resolve()
    base = project.resolve()
    if any(target == base / name for name in DRAFT_FILES):
        return True
    if any(target.is_relative_to(base / name) for name in DRAFT_EXCLUDED):
        return False
    return any(target.is_relative_to(base / root) and target != base / root for root in DRAFT_ROOTS)


def draft_command_allowed(command: object) -> bool:
    """True for one read-only search, read-only git, or one of ``_FORMS`` with only its
    options, as one plain command, also with one ``rtk`` or ``rtk bypass`` at its start or
    right after ``uv run``."""
    command = without_rtk(command)
    if is_read_only_search(command):
        return True  # reading crosses no lane (L-41)
    if not isinstance(command, str) or SHELL_OPERATORS & set(command):
        return False
    try:
        words = shlex.split(command)
    except ValueError:
        return False
    if is_read_only_git(words):
        return True
    for form, options in _FORMS.items():
        if tuple(words[: len(form)]) == form:
            rest = words[len(form) :]
            return all(word.split("=", 1)[0] in options for word in rest if word.startswith("-"))
    return False
