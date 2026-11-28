"""Checks that every maker agent is fenced into its lane (ADR-19).

A maker agent must carry a Bash hook and a Write|Edit hook that name the guard's maker
modes, and no tool the hooks do not cover. The guard's write roots must equal the
profile's paths, so a moved folder cannot leave a lane silently wider or empty, and the
guard and gate scripts must stay outside the software engineer's lane. Like the other
doc tests, each checker is tested first on a sample that breaks it.
"""

import re

from guard_makers import CODE_ROOTS, PROTECTED_SCRIPTS, TEST_ROOTS
from support.team_files import AGENTS, ROOT, frontmatter, frontmatter_block

PROFILE = ROOT / "docs" / "team" / "profile.md"
ROSTER = ROOT / "docs" / "team" / "roster.md"
MAKER_TOOLS = {"Read", "Grep", "Glob", "Bash", "Write", "Edit"}
LANES = {
    "test-engineer": ("test-write", "test-bash"),
    "software-engineer": ("code-write", "code-bash"),
}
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


# --- the checkers can fail ---------------------------------------------------

FENCED = """---
name: m
tools: Read, Grep, Glob, Bash, Write, Edit
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "python3 \\"${CLAUDE_PROJECT_DIR}/scripts/claude_guard.py\\" code-bash"
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: "python3 \\"${CLAUDE_PROJECT_DIR}/scripts/claude_guard.py\\" code-write"
---
Body
"""


def test_a_fenced_maker_has_no_problems() -> None:
    assert maker_problems("m", FENCED, "code-write", "code-bash") == []


def test_an_unfenced_maker_is_found() -> None:
    bare = "---\nname: m\ntools: Read, Bash, Write, NotebookEdit\n---\n"
    assert maker_problems("m", bare, "code-write", "code-bash") == [
        "m: tool NotebookEdit is not covered by the hooks",
        "m: no Bash hook calling the guard with code-bash",
        "m: no Write|Edit hook calling the guard with code-write",
    ]
    # the other maker's lane, a mode of another agent, or another script: all unfenced
    assert maker_problems("m", FENCED, "test-write", "code-bash") == [
        "m: no Write|Edit hook calling the guard with test-write"
    ]
    assert maker_problems("m", FENCED, "code-write", "test-bash") == [
        "m: no Bash hook calling the guard with test-bash"
    ]
    assert maker_problems(
        "m", FENCED.replace(" code-bash", " qa-bash"), "code-write", "code-bash"
    ) == ["m: no Bash hook calling the guard with code-bash"]
    assert maker_problems(
        "m", FENCED.replace(" code-bash", " maker-bash"), "code-write", "code-bash"
    ) == ["m: no Bash hook calling the guard with code-bash"]
    assert maker_problems(
        "m", FENCED.replace("claude_guard.py", "guard.py"), "code-write", "code-bash"
    ) == [
        "m: no Bash hook calling the guard with code-bash",
        "m: no Write|Edit hook calling the guard with code-write",
    ]


def test_makers_and_paths_are_read() -> None:
    roster = (
        "## Tiers\n| `a` | maker | sonnet | medium | - |\n| `b` | checker | opus | high | - |\n"
    )
    assert makers(roster) == ["a"]
    assert makers("## Skills\n| `a` | maker | sonnet | medium | - |\n") == []
    profile = "## Paths\n\n- source: `src/x/`\n- tests: `tests/`\n\n## Scripts\n- s: `y`\n"
    assert profile_paths(profile) == {"source": "src/x", "tests": "tests"}


# --- the repository ------------------------------------------------------------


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


def test_the_new_guard_and_gate_scripts_are_protected() -> None:
    assert {
        "scripts/run_gates.py",
        "scripts/lane_fingerprint.py",
        "scripts/guard_moves.py",
        "scripts/guard_embedded.py",
    } <= set(PROTECTED_SCRIPTS)


def test_the_lanes_equal_the_profile_paths() -> None:
    paths = profile_paths(PROFILE.read_text(encoding="utf-8"))
    assert (paths["tests"],) == TEST_ROOTS
    assert (paths["source"], paths["scripts"]) == CODE_ROOTS


def test_the_guard_and_gate_scripts_are_outside_the_code_lane() -> None:
    guard = (ROOT / "scripts" / "claude_guard.py").read_text(encoding="utf-8")
    imported = {
        f"scripts/{name}.py" for name in re.findall(r"^from (guard_\w+) import", guard, re.M)
    }
    required = {"scripts/claude_guard.py", "scripts/check_traceability.py", *imported}
    assert required <= set(PROTECTED_SCRIPTS)
    listed = PROFILE.read_text(encoding="utf-8").split("- guard and gate scripts", 1)[1]
    assert re.findall(r"`([^`]+)`", listed.splitlines()[0]) == list(PROTECTED_SCRIPTS)
    assert all((ROOT / path).is_file() for path in PROTECTED_SCRIPTS)
