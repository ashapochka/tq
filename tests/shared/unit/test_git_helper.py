"""Fitness test (D2): a test runs a writing git command only through ``team_support.git_repo``.

A direct ``subprocess.run(["git", "commit", ...])`` picks up the developer's git
configuration (signing, hooks, identity). The check reads every test file as a syntax tree.
"""

import ast
from pathlib import Path

import pytest

from team_support.git_repo import git

TESTS = Path(__file__).resolve().parents[2]
HELPER = TESTS / "team" / "team_support" / "git_repo.py"
PROGRAM_CALLS = {"run", "check_call", "check_output", "call", "Popen", "system"}
WRITING = {"init", "add", "commit", "mv", "rm", "checkout", "config"}

BREAKING_SAMPLE = """\
import subprocess

def make(repo):
    subprocess.run(["git", "commit", "-qm", "x"], cwd=repo, check=True)
    subprocess.check_call(["git", "-c", "user.name=n", "add", "-A"], cwd=repo)
    run(["git", "commit", "-qm", "y"], cwd=repo)
    subprocess.run("git commit -m x", shell=True)
    os.system("git commit -m z")
    command = ["git", "add", "-A"]
    subprocess.run(command, cwd=repo)
    other: list[str] = ["git", "rm", "x"]
    subprocess.run(other)
    later = ["echo", "hi"]
    later = ["git", "add", "-A"]
    subprocess.run(later)
"""

READING_SAMPLE = """\
import subprocess

def look(repo):
    subprocess.run(["git", "ls-files"], cwd=repo, check=True)
    subprocess.run(["echo", "commit"], cwd=repo, check=True)
"""


def is_git_writing(command: ast.expr, assigned: dict[str, list[ast.expr]]) -> bool:
    """Whether ``command`` is ``git`` with a writing subcommand.

    ``command`` is a literal list or tuple, a string of words, or a name that any
    assignment in the file (``assigned``, every value of each name) gave one of those.
    """
    if isinstance(command, ast.Name):
        return any(is_git_writing(value, {}) for value in assigned.get(command.id, []))
    if isinstance(command, ast.Constant) and isinstance(command.value, str):
        words = command.value.split()
        return words[:1] == ["git"] and bool(WRITING.intersection(words))
    if not isinstance(command, ast.List | ast.Tuple) or not command.elts:
        return False
    first = command.elts[0]
    if not (isinstance(first, ast.Constant) and first.value == "git"):
        return False
    words = [word.value for word in command.elts if isinstance(word, ast.Constant)]
    return bool(WRITING.intersection(words))


def called_name(call: ast.Call) -> str:
    """The name a call uses, ``run`` for both ``run(...)`` and ``subprocess.run(...)``."""
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return call.func.id if isinstance(call.func, ast.Name) else ""


def assigned_values(tree: ast.AST) -> dict[str, list[ast.expr]]:
    """Every value assigned to each name, by ``=`` or an annotated ``name: type = value``."""
    assigned: dict[str, list[ast.expr]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    assigned.setdefault(target.id, []).append(node.value)
        elif isinstance(node, ast.AnnAssign) and node.value and isinstance(node.target, ast.Name):
            assigned.setdefault(node.target.id, []).append(node.value)
    return assigned


def direct_writing_calls(source: str, label: str) -> list[str]:
    """Name each place that runs ``git`` with a writing subcommand outside the helper.

    A place is the first argument of a ``subprocess`` function (also called by its bare
    name) or of ``os.system``, a command in a tuple a ``for`` loop walks, or a local
    function named ``git`` (a private copy of the helper).
    """
    tree = ast.parse(source)
    assigned = assigned_values(tree)
    found: list[int] = []
    for node in ast.walk(tree):
        commands: list[ast.expr] = []
        if isinstance(node, ast.Call) and called_name(node) in PROGRAM_CALLS and node.args:
            commands = [node.args[0]]
        elif isinstance(node, ast.For) and isinstance(node.iter, ast.List | ast.Tuple):
            commands = list(node.iter.elts)
        elif isinstance(node, ast.FunctionDef) and node.name in {"git", "_git"}:
            found.append(node.lineno)
        found += [command.lineno for command in commands if is_git_writing(command, assigned)]
    return [f"{label}:{number}" for number in sorted(found)]


def test_the_check_names_a_direct_writing_git_call_in_a_sample() -> None:
    assert direct_writing_calls(BREAKING_SAMPLE, "sample.py") == [
        "sample.py:4",
        "sample.py:5",
        "sample.py:6",
        "sample.py:7",
        "sample.py:8",
        "sample.py:10",
        "sample.py:12",
        "sample.py:15",
    ]


def test_the_check_lets_read_only_git_and_other_programs_pass() -> None:
    assert direct_writing_calls(READING_SAMPLE, "sample.py") == []


def test_no_test_runs_a_writing_git_command_outside_the_helper() -> None:
    found: list[str] = []
    for path in sorted(TESTS.rglob("*.py")):
        if path != HELPER:
            label = str(path.relative_to(TESTS))
            found += direct_writing_calls(path.read_text(encoding="utf-8"), label)
    assert found == []


def test_the_helper_ignores_the_developers_git_configuration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = tmp_path / "developer.gitconfig"
    config.write_text("[commit]\n\tgpgsign = true\n[gpg]\n\tprogram = /bin/false\n")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "commit.gpgsign")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "true")
    ignore = tmp_path / "devconfig" / "git" / "ignore"
    ignore.parent.mkdir(parents=True)
    ignore.write_text("a.txt\n")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "devconfig"))
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "a.txt").write_text("a")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "first")
    assert git(repo, "log", "--format=%an <%ae>").strip() == "t <t@example.com>"
