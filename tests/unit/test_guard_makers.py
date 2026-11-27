"""Tests of the maker agents' lanes (ADR-19): where each may write, which commands it may run.

The test engineer writes only tests, the software engineer only source and scripts (minus
the guard and gate scripts), and both may run only the gates in read-only forms. These
hooks catch accidents; the Lead's fingerprint of the other lane is the real check.
"""

from pathlib import Path

import pytest

from claude_guard import decide

PROJECT = Path(__file__).resolve().parents[2]


def bash(command: str) -> dict[str, object]:
    return {"tool_name": "Bash", "tool_input": {"command": command}}


def write(file_path: str, tool: str = "Write") -> dict[str, object]:
    return {"tool_name": tool, "tool_input": {"file_path": file_path}}


def kind(mode: str, payload: object, project: Path = PROJECT) -> str:
    return decide(mode, payload, project).kind


# --- writes -------------------------------------------------------------------


@pytest.mark.parametrize("path", ["tests/unit/test_new.py", "tests/features/x.feature"])
def test_the_test_engineer_may_write_tests(path: str) -> None:
    for tool in ("Write", "Edit"):
        assert kind("test-write", write(str(PROJECT / path), tool)) == "allow", path


@pytest.mark.parametrize(
    "path",
    [
        "src/tq/service.py",
        "scripts/qa_run.py",
        "openspec/specs/x/spec.md",
        "pyproject.toml",
        "tests",
    ],
)
def test_the_test_engineer_may_not_write_elsewhere(path: str) -> None:
    decision = decide("test-write", write(str(PROJECT / path)), PROJECT)
    assert decision.kind == "deny", path
    assert "test engineer" in decision.reason


@pytest.mark.parametrize("path", ["src/tq/service.py", "src/tq/new.py", "scripts/qa_lib/files.py"])
def test_the_software_engineer_may_write_source_and_scripts(path: str) -> None:
    for tool in ("Write", "Edit"):
        assert kind("code-write", write(str(PROJECT / path), tool)) == "allow", path


@pytest.mark.parametrize(
    "path",
    [
        "tests/unit/test_service.py",
        "openspec/specs/x/spec.md",
        "openspec/changes/c/tasks.md",
        ".claude/agents/x.md",
        "pyproject.toml",
        "CLAUDE.md",
        "scripts/claude_guard.py",
        "scripts/guard_makers.py",
        "scripts/guard_shell.py",
        "scripts/check_traceability.py",
        "src",
        "src/other.py",
    ],
)
def test_the_software_engineer_may_not_write_tests_specs_guards_or_gates(path: str) -> None:
    decision = decide("code-write", write(str(PROJECT / path)), PROJECT)
    assert decision.kind == "deny", path
    assert "software engineer" in decision.reason


def test_a_symlink_out_of_a_lane_is_denied(tmp_path: Path) -> None:
    project = tmp_path / "p"
    (project / "src" / "tq").mkdir(parents=True)
    (project / "tests").mkdir()
    (project / "src" / "tq" / "link").symlink_to(project / "tests")
    assert (
        kind("code-write", write(str(project / "src" / "tq" / "link" / "t.py")), project) == "deny"
    )
    assert kind("code-write", write(str(project / "src" / "tq" / "ok.py")), project) == "allow"


@pytest.mark.parametrize("mode", ["test-write", "code-write"])
def test_a_relative_or_missing_path_is_denied(mode: str) -> None:
    assert kind(mode, write("tests/unit/x.py")) == "deny"
    assert kind(mode, {"tool_name": "Write", "tool_input": {}}) == "deny"


# --- commands -------------------------------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "uv run pytest",
        "uv run pytest tests/unit/test_service.py -q",
        "uv run pytest --cov",
        "uv run ruff check --no-cache",
        "uv run ruff check --no-cache src/tq/service.py",
        "uv run ruff format --check --no-cache",
        "uv run ruff format --no-cache --diff src",
        "uv run mypy",
        "uv run python scripts/check_traceability.py",
        "uv run python scripts/check_traceability.py --change add-x",
        "uv run pytest -q -x -k 'list and not done' tests/unit",
        "uv run pytest -ra --tb=short --no-cov tests/unit/test_service.py::test_x",
        "uv run pytest --lf -vv",
        "uv run ruff check --no-cache --statistics --output-format=concise",
        "uv run mypy src/tq/service.py",
        "git status --short",
        "git diff HEAD",
        "git log --oneline -3",
    ],
)
def test_a_maker_may_run_the_gates_and_read_only_git(command: str) -> None:
    assert kind("maker-bash", bash(command)) == "allow", command


@pytest.mark.parametrize(
    "command",
    [
        "uv run ruff check --fix",
        "uv run ruff check --config fix=true",
        "uv run ruff check --output-file pyproject.toml",
        "uv run ruff check -o pyproject.toml",
        "uv run pytest --basetemp=docs",
        "uv run pytest --junitxml=x.xml",
        "uv run pytest --junit-xml x.xml",
        "uv run pytest -o addopts=",
        "uv run mypy --install-types --non-interactive",
        "uv run pytest --override-ini=addopts=",
        "uv run pytest -qo addopts=",
        "uv run pytest -c other.ini",
        "uv run pytest --rootdir=docs",
        "uv run pytest --confcutdir=docs",
        "uv run pytest --cov-config=x",
        "uv run pytest --cov-report=html:docs",
        "uv run pytest --debug=pyproject.toml",
        "uv run pytest -p no:cacheprovider",
        "uv run mypy --html-report docs",
        "uv run mypy --cache-dir x",
        "uv run ruff check --cache-dir x",
        "uv run ruff check --select ALL",
        "uv run python scripts/check_traceability.py --root /tmp",
        "uv run ruff check --fix-only src",
        "uv run ruff check --unsafe-fixes",
        "uv run ruff check --add-noqa",
        "uv run ruff format",
        "uv run ruff format src/tq/service.py",
        "uv add requests",
        "uv sync",
        "uv run --with requests pytest",
        "uv run python -c 'print(1)'",
        "uv run python scripts/qa_run.py --all",
        "python3 -m pytest",
        "sed -i s/a/b/ tests/unit/test_x.py",
        "git diff --output=/tmp/x",
        "git commit -m x",
        "git checkout -- tests",
        "uv run pytest; rm -rf tests",
        "uv run pytest && git commit -am x",
        "uv run pytest > out.txt",
        "uv run pytest $(echo tests)",
        "uv run pytest 'unclosed",
        "",
    ],
)
def test_a_maker_is_denied_every_other_command(command: str) -> None:
    decision = decide("maker-bash", bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "gates" in decision.reason


@pytest.mark.parametrize("mode", ["test-write", "code-write", "maker-bash"])
@pytest.mark.parametrize(
    "payload", [None, [1, 2], {"tool_input": 5}, {"tool_input": {"command": 5}}]
)
def test_malformed_input_is_denied(mode: str, payload: object) -> None:
    assert kind(mode, payload) == "deny"
