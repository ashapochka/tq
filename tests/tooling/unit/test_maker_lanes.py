"""Checks that every maker agent is fenced into its lane (ADR-19).

A maker agent must carry a Bash hook and a Write|Edit hook that name the guard's maker
modes, and no tool the hooks do not cover. The guard and gate scripts must stay outside the
software engineer's lane. Like the other doc tests, each checker is tested first on a sample
that breaks it. The tests that compare the guards with the roster, the profile or the agent
files are in ``tests/shared/unit/test_maker_lanes_shared.py`` (ADR-36, area rule).
"""

import ast
import sys
from collections.abc import Iterable
from pathlib import Path

from guard_makers import PROTECTED_SCRIPTS
from lane_ops import CHECK_INPUTS
from support.maker_checks import (
    command_prefix_problems,
    maker_problems,
    makers,
)
from support.team_files import ROOT
from team_lib.repo_map import map_keys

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
    sample = "- `src/x/` (key: source)\n- `tests/` (key: tests)\n- `y`: no key\n"
    assert map_keys(sample) == {"source": ("src/x/",), "tests": ("tests/",)}


# --- the repository ------------------------------------------------------------


def test_the_draft_guard_imports_only_the_standard_library_and_the_guards() -> None:
    stems = {Path(path).stem for path in PROTECTED_SCRIPTS}
    source = (ROOT / "scripts" / "guard_draft.py").read_text(encoding="utf-8")
    assert foreign_imports(source, stems) == []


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


def test_a_hook_command_off_the_guard_is_found() -> None:
    assert command_prefix_problems("m", FENCED) == []
    off = FENCED.replace('python3 \\"${CLAUDE_PROJECT_DIR}', 'python3 \\"/tmp')
    assert len(command_prefix_problems("m", off)) == 2
    assert len(command_prefix_problems("m", FENCED.replace("python3", "python"))) == 2
