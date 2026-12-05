"""Checkers of the maker agents' hooks, the roster and the profile's Paths (ADR-19).

Shared by ``tests/tooling/unit/test_maker_lanes.py`` and
``tests/shared/unit/test_maker_lanes_shared.py``. Nothing here reads a project file when it is
imported; each function works on the text it is given.
"""

import re

from support.team_files import frontmatter, frontmatter_block

MAKER_TOOLS = {"Read", "Grep", "Glob", "Bash", "Write", "Edit"}
GUARD_PREFIX = '"python3 \\"${CLAUDE_PROJECT_DIR}/scripts/claude_guard.py\\" '
ROSTER_KIND = re.compile(r"^\| `(?P<agent>[a-z-]+)` \| (?P<kind>\w+) \|")
PATH_ENTRY = re.compile(r"^- (?P<role>[^:]+): `(?P<path>[^`]+)`")


def hooks_of(text: str) -> list[tuple[str, str]]:
    """The (matcher, command) pairs of an agent's frontmatter hooks."""
    pairs, matcher = [], ""
    for line in frontmatter_block(text).splitlines():
        stripped = line.strip().removeprefix("- ")
        if stripped.startswith("matcher:"):
            matcher = stripped.partition(":")[2].strip().strip('"')
        elif stripped.startswith("command:"):
            pairs.append((matcher, stripped.partition(":")[2].strip()))
    return pairs


def maker_problems(name: str, text: str, write_mode: str, bash_mode: str) -> list[str]:
    """What leaves a maker agent unfenced, given the write and Bash modes its lane needs."""
    tools = {tool.strip() for tool in frontmatter(text).get("tools", "").split(",")}
    problems = [
        f"{name}: tool {tool} is not covered by the hooks" for tool in sorted(tools - MAKER_TOOLS)
    ]
    hooks = hooks_of(text)
    if ("Bash", guard_command(bash_mode)) not in hooks:
        problems.append(f"{name}: no Bash hook calling the guard with {bash_mode}")
    if ("Write|Edit", guard_command(write_mode)) not in hooks:
        problems.append(f"{name}: no Write|Edit hook calling the guard with {write_mode}")
    return problems


def guard_command(mode: str) -> str:
    """The hook command line that runs the project guard in ``mode``."""
    return f'"python3 \\"${{CLAUDE_PROJECT_DIR}}/scripts/claude_guard.py\\" {mode}"'


def makers(roster: str) -> list[str]:
    """The agents of kind ``maker`` in the roster's Tiers table."""
    roster = roster.split("## Tiers", 1)[-1].split("\n## ", 1)[0] if "## Tiers" in roster else ""
    return [
        m["agent"]
        for line in roster.splitlines()
        if (m := ROSTER_KIND.match(line)) and m["kind"] == "maker"
    ]


def profile_paths(text: str) -> dict[str, str]:
    """The profile's Paths entries, role to path without a trailing slash."""
    section = text.split("## Paths", 1)[1].split("\n## ", 1)[0]
    return {
        m["role"]: m["path"].rstrip("/")
        for line in section.splitlines()
        if (m := PATH_ENTRY.match(line))
    }


def command_prefix_problems(name: str, text: str) -> list[str]:
    """The hook commands of an agent that do not start with the project guard."""
    return [
        f"{name}: {command}"
        for _, command in hooks_of(text)
        if not command.startswith(GUARD_PREFIX)
    ]
