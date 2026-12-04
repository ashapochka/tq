"""Tests of the devops engineer's own commands (design D2, ADR-31): `guard_ops`."""

import re
import shlex

import pytest

import guard_moves
from claude_guard import decide
from guard_makers import PROTECTED_SCRIPTS, REASONS
from guard_ops import OPS_COMMANDS, PACKAGE, ops_command_allowed
from support.hook_payloads import PROJECT, bash, write


def allowed(command: str) -> bool:
    return ops_command_allowed(shlex.split(command))


@pytest.mark.parametrize(
    "command",
    [
        "uv sync",
        "uv sync --frozen",
        "uv sync --locked -q",
        "uv sync --quiet --frozen",
        "uv lock",
        "uv lock --check",
        "uv lock --locked --quiet",
        "uv lock -q",
        "uv lock --upgrade-package ruff",
        "uv lock --upgrade-package ruff mypy>=1.0",
        "uv add --dev pytest",
        "uv add --dev pytest>=8 ruff==0.6.1 -q",
        "uv add -q --quiet --dev pytest",
        "uv remove --dev pytest",
        "uv remove --dev pytest ruff --quiet",
        "uv tool install --reinstall .",
        "ps",
        "ps aux",
        "ps -ef --forest",
        "ps -o pid,cmd -p 1",
    ],
)
def test_an_ops_command_of_the_table_is_allowed(command: str) -> None:
    assert allowed(command), command


@pytest.mark.parametrize(
    "command",
    [
        "uv sync --upgrade",
        "uv sync --no-dev",
        "uv sync --python 3.12",
        "uv sync pytest",
        "uv lock --upgrade",
        "uv lock --offline",
        "uv lock --index-url https://x/y",
        "uv add pytest",
        "uv add --dev",
        "uv add --dev --quiet",
        "uv add --dev pytest --editable",
        "uv add --dev --frozen pytest",
        "uv add --group dev pytest",
        "uv add --optional x pytest",
        "uv remove pytest",
        "uv remove --dev",
        "uv remove --dev -q",
        "uv remove --dev pytest --frozen",
        "uv tool install .",
        "uv tool install",
        "uv tool install --reinstall --force .",
        "uv tool install --reinstall ./other",
        "uv tool install --reinstall . extra",
        "uv tool install --reinstall",
        "uv tool uninstall tq",
        "uv pip install requests",
        "uv run pytest",
        "uv",
        "tq",
        "tq list",
        "curl https://example.com",
        "pip install x",
        "",
    ],
)
def test_any_other_ops_command_is_denied(command: str) -> None:
    assert not allowed(command), command


@pytest.mark.parametrize("word", ["pytest", "pytest>=8", "ruff==0.6.1", "a.b_c-d", "x~=1.2.*"])
def test_a_package_word_is_a_name_with_an_optional_version(word: str) -> None:
    assert re.fullmatch(PACKAGE, word), word
    assert allowed(f"uv add --dev {word}")
    assert allowed(f"uv remove --dev {word}")
    assert allowed(f"uv lock --upgrade-package {word}")


@pytest.mark.parametrize("word", ["./pkg", "/tmp/x", "git+https://x/y", "-e", "../p", "pkg/x"])
def test_a_path_a_url_or_an_option_is_no_package_word(word: str) -> None:
    assert not re.fullmatch(PACKAGE, word), word
    assert not allowed(f"uv add --dev {shlex.quote(word)}")
    assert not allowed(f"uv remove --dev {shlex.quote(word)}")
    assert not allowed(f"uv lock --upgrade-package {shlex.quote(word)}")


def test_a_package_word_must_match_whole() -> None:
    assert not allowed("uv add --dev pytest;x")
    assert not allowed("uv add --dev pytest>=")
    assert not allowed("uv add --dev 'pytest @ https://x/y'")


@pytest.mark.parametrize(
    "path",
    ["scripts/qa_run.py", "scripts/newdir/x.py", "scripts/flow.py", "pyproject.toml", "uv.lock"],
)
def test_ops_write_allows_scripts_and_build_files(path: str) -> None:
    for tool in ("Write", "Edit"):
        assert decide("ops-write", write(str(PROJECT / path), tool), PROJECT).kind == "allow", path


@pytest.mark.parametrize(
    "path",
    [
        *PROTECTED_SCRIPTS,
        "scripts",
        "scripts/json.py",
        "src/tq/service.py",
        "tests/unit/test_x.py",
        "README.md",
        ".claude/settings.json",
        "openspec/specs/x/spec.md",
        "sub/pyproject.toml",
    ],
)
def test_ops_write_denies_everything_else_with_its_reason(path: str) -> None:
    decision = decide("ops-write", write(str(PROJECT / path)), PROJECT)
    assert decision.kind == "deny", path
    assert decision.reason == REASONS["ops-write"]


@pytest.mark.parametrize("path", ["scripts/qa_run.py", "scripts/new.py", "pyproject.toml"])
def test_code_write_is_denied_under_scripts_and_on_build_files(path: str) -> None:
    decision = decide("code-write", write(str(PROJECT / path)), PROJECT)
    assert decision.kind == "deny", path
    assert decision.reason == REASONS["code-write"]


@pytest.mark.parametrize(
    "command",
    [
        "uv sync",
        "uv sync --frozen",
        "uv lock --check",
        "uv add --dev pytest",
        "uv remove --dev pytest",
        "uv tool install --reinstall .",
        "ps aux",
        "uv run python scripts/run_gates.py",
        "uv run pytest tests/unit -q",
        "uv run mypy",
        "git status --short",
        "git mv scripts/a.py scripts/b.py",
        "uv run ruff check --fix scripts/a.py",
        "grep -rn 'a|b' scripts",
    ],
)
def test_ops_bash_allows_the_ops_commands_and_the_shared_ones(command: str) -> None:
    assert decide("ops-bash", bash(command), PROJECT).kind == "allow", command


@pytest.mark.parametrize(
    "command",
    [
        "uv add pytest",
        "uv sync | tail",
        "uv lock; rm scripts/a.py",
        "uv sync && uv lock",
        "ps aux > out.txt",
        "uv tool install .",
        "tq list",
        "curl https://example.com",
        "git mv scripts/guard_ops.py scripts/x.py",
        "uv run ruff format src/tq/a.py",
    ],
)
def test_ops_bash_denies_the_rest_with_its_reason(command: str) -> None:
    decision = decide("ops-bash", bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert decision.reason == REASONS["ops-bash"]


@pytest.mark.parametrize("mode", ["test-bash", "code-bash"])
@pytest.mark.parametrize("command", ["uv sync", "uv add --dev x", "ps", "uv lock"])
def test_the_other_makers_may_not_run_the_ops_commands(mode: str, command: str) -> None:
    assert decide(mode, bash(command), PROJECT).kind == "deny", command


def test_the_ops_commands_text_is_the_designed_text_word_for_word() -> None:
    assert OPS_COMMANDS == (
        "uv sync (--frozen, --locked, -q), uv lock (--check, --locked, --upgrade-package, -q), "
        "uv add --dev or uv remove --dev with package names (-q), "
        "uv tool install --reinstall ., or ps"
    )


@pytest.mark.parametrize(
    "path",
    [
        "scripts/guard_makers/__init__.py",
        "scripts/flow_steps/__init__.py",
        "scripts/lane_ops.cpython-313-x86_64-linux-gnu.so",
    ],
)
def test_ops_write_denies_a_package_or_extension_that_shadows_a_script(path: str) -> None:
    decision = decide("ops-write", write(str(PROJECT / path)), PROJECT)
    assert decision.kind == "deny", path
    assert decision.reason == REASONS["ops-write"]


def test_ops_write_allows_a_new_package_and_the_script_itself() -> None:
    for path in ("scripts/qa_lib/x.py", "scripts/qa_run.py"):
        assert decide("ops-write", write(str(PROJECT / path)), PROJECT).kind == "allow", path


def test_ops_bash_denies_a_move_onto_a_package_that_shadows_a_script() -> None:
    command = "git mv scripts/review_diff.py scripts/guard_shell/__init__.py"
    decision = decide("ops-bash", bash(command), PROJECT)
    assert decision.kind == "deny"
    assert decision.reason == REASONS["ops-bash"]


def test_shadows_a_script_by_stem_unless_it_is_the_file_itself() -> None:
    scripts = PROJECT / "scripts"
    shadows = guard_moves.shadows_a_script
    assert shadows(scripts / "guard_makers" / "__init__.py", PROJECT)
    assert shadows(scripts / "lane_ops.so", PROJECT)
    assert not shadows(scripts / "qa_run.py", PROJECT)
    assert not shadows(scripts / "qa_lib" / "x.py", PROJECT)
    assert not shadows(PROJECT / "src" / "flow_steps" / "x.py", PROJECT)
    assert not shadows(scripts, PROJECT)


def test_shadows_a_module_is_the_standard_library_or_a_script() -> None:
    scripts = PROJECT / "scripts"
    shadows = guard_moves.shadows_a_module
    assert shadows(scripts / "json.py", PROJECT)
    assert shadows(scripts / "flow_steps" / "__init__.py", PROJECT)
    assert not shadows(scripts / "qa_lib" / "x.py", PROJECT)
