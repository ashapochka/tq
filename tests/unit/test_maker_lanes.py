"""Checks that every maker agent is fenced into its lane (ADR-19).

A maker agent must carry a Bash hook and a Write|Edit hook that name the guard's maker
modes, and no tool the hooks do not cover. The guard's write roots must equal the
profile's paths, so a moved folder cannot leave a lane silently wider or empty, and the
guard and gate scripts must stay outside the software engineer's lane. Like the other
doc tests, each checker is tested first on a sample that breaks it.
"""

import ast
import re
import sys
from collections.abc import Iterable
from pathlib import Path

from guard_draft import DRAFT_EXCLUDED, DRAFT_FILES, DRAFT_MODES, DRAFT_ROOTS
from guard_makers import CODE_ROOTS, OPS_FILES, OPS_ROOTS, PROTECTED_SCRIPTS, TEST_ROOTS
from lane_ops import CHECK_INPUTS
from support.team_files import AGENTS, ROOT, frontmatter, frontmatter_block

PROFILE = ROOT / "docs" / "team" / "profile.md"
ROSTER = ROOT / "docs" / "team" / "roster.md"
MAKER_TOOLS = {"Read", "Grep", "Glob", "Bash", "Write", "Edit"}
LANES = {
    "test-engineer": ("test-write", "test-bash"),
    "software-engineer": ("code-write", "code-bash"),
    "devops-engineer": ("ops-write", "ops-bash"),
    "drafter": ("draft-write", "draft-bash"),
}
GUARD_PREFIX = '"python3 \\"${CLAUDE_PROJECT_DIR}/scripts/claude_guard.py\\" '
CHECK_SCRIPTS = [  # design D1, in order
    "scripts/check_traceability.py",
    "scripts/run_gates.py",
    "scripts/lane_fingerprint.py",
    "scripts/flow.py",
    "scripts/flow_steps.py",
    "scripts/flow_red.py",
    "scripts/flow_qa.py",
    "scripts/lane_ops.py",
]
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


def profile_line(label: str) -> list[str]:
    """The backticked words of the profile's Paths entry that starts with ``- label``."""
    text = PROFILE.read_text(encoding="utf-8").split("## Paths", 1)[1].split("\n## ", 1)[0]
    lines = [line for line in text.splitlines() if line.startswith(f"- {label}")]
    return re.findall(r"`([^`]+)`", lines[0]) if lines else []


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


def test_the_draft_guard_imports_only_the_standard_library_and_the_guards() -> None:
    stems = {Path(path).stem for path in PROTECTED_SCRIPTS}
    source = (ROOT / "scripts" / "guard_draft.py").read_text(encoding="utf-8")
    assert foreign_imports(source, stems) == []


def test_the_check_scripts_are_in_the_ops_lane_and_watched() -> None:
    checks = profile_line("check scripts (in the devops engineer's lane, watched at G2)")
    assert checks == CHECK_SCRIPTS
    assert not set(checks) & set(PROTECTED_SCRIPTS)
    watched = profile_line("watched at G2")
    assert set(checks) | {"pyproject.toml"} <= set(watched)


# --- D9: the guards stay out of reach (ADR-31 rules 3 and 4) ------------------------------


def imported_names(nodes: Iterable[ast.AST]) -> list[str]:
    """Top-level names of the modules the given import nodes load (absolute imports only)."""
    names: list[str] = []
    for node in nodes:
        if isinstance(node, ast.Import):
            names += [alias.name.split(".")[0] for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.append(node.module.split(".")[0])
    return names


def foreign_imports(source: str, protected_stems: set[str]) -> list[str]:
    """Imported modules anywhere in the source (nested imports too), not stdlib or a guard."""
    names = imported_names(ast.walk(ast.parse(source)))
    return [n for n in names if n not in sys.stdlib_module_names and n not in protected_stems]


def test_an_import_nested_in_a_function_is_found() -> None:
    assert foreign_imports("def f():\n    import team_lib\n", set()) == ["team_lib"]


def check_task_problems(source: str, check_stems: set[str]) -> list[str]:
    """Modules imported at module level that are neither standard library nor check inputs."""
    names = imported_names(ast.parse(source).body)
    return [n for n in names if n not in sys.stdlib_module_names and n not in check_stems]


def test_a_module_level_import_outside_the_check_inputs_is_found() -> None:
    assert check_task_problems("import os\nimport team_lib\n", {"flow_qa"}) == ["team_lib"]
    assert check_task_problems("from flow_qa import x\n", {"flow_qa"}) == []
    assert check_task_problems("def f():\n    import team_lib\n", set()) == []


def test_flow_loads_only_standard_library_modules_and_check_inputs_at_module_level() -> None:
    stems = {Path(path).stem for path in CHECK_INPUTS}
    source = (ROOT / "scripts" / "flow.py").read_text(encoding="utf-8")
    assert check_task_problems(source, stems) == []


def test_a_guard_that_imports_outside_the_standard_library_is_found() -> None:
    assert foreign_imports("import team_lib\nimport os\n", {"guard_shell"}) == ["team_lib"]
    assert foreign_imports("from team_lib.x import y\n", set()) == ["team_lib"]
    assert foreign_imports("import os\nfrom guard_shell import X\n", {"guard_shell"}) == []


def test_the_guard_scripts_import_only_the_standard_library_and_each_other() -> None:
    stems = {Path(path).stem for path in PROTECTED_SCRIPTS}
    for path in PROTECTED_SCRIPTS:
        source = (ROOT / path).read_text(encoding="utf-8")
        assert foreign_imports(source, stems) == [], path


def command_prefix_problems(name: str, text: str) -> list[str]:
    """The hook commands of an agent that do not start with the project guard."""
    return [
        f"{name}: {command}"
        for _, command in hooks_of(text)
        if not command.startswith(GUARD_PREFIX)
    ]


def test_a_hook_command_off_the_guard_is_found() -> None:
    assert command_prefix_problems("m", FENCED) == []
    off = FENCED.replace('python3 \\"${CLAUDE_PROJECT_DIR}', 'python3 \\"/tmp')
    assert len(command_prefix_problems("m", off)) == 2
    assert len(command_prefix_problems("m", FENCED.replace("python3", "python"))) == 2


def test_every_maker_hook_command_starts_with_the_project_guard() -> None:
    for name in LANES:
        text = (AGENTS / f"{name}.md").read_text(encoding="utf-8")
        assert hooks_of(text), name
        assert command_prefix_problems(name, text) == [], name
