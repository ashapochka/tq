"""Tests of the guard behind the Claude Code hooks: what asks, what is allowed, what is denied."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import claude_guard
from claude_guard import decide
from guard_search import SEARCH_REASON

PROJECT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT / "scripts" / "claude_guard.py"


def bash(command: str) -> dict[str, object]:
    return {"tool_name": "Bash", "tool_input": {"command": command}}


def write(file_path: str, tool: str = "Write") -> dict[str, object]:
    return {"tool_name": tool, "tool_input": {"file_path": file_path}}


# --- the QA agent: Bash allowlist ---------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "uv run python scripts/qa_run.py --all",
        "uv run python scripts/qa_run.py --since HEAD~1",
        "uv run python scripts/qa_run.py --ids QA-001,QA-002",
        "uv run python scripts/qa_run.py --explore qa/scratch/try.md",
        "uv run python scripts/qa_run.py --check-defects",
        "git diff --name-only HEAD~1",
        "git log --oneline -5",
        "git show --stat HEAD",
        "git status --short",
    ],
)
def test_the_qa_agent_may_run_the_runner_and_read_only_git(command: str) -> None:
    assert decide("qa-bash", bash(command), PROJECT).kind == "allow", command


@pytest.mark.parametrize(
    "command",
    [
        "tq list",
        "uv run tq add x",
        "XDG_DATA_HOME=/tmp/x tq list",
        "sqlite3 ~/.local/share/tq/tq.db .dump",
        "rm -rf qa",
        "sed -i s/a/b/ ~/.local/share/tq/tq.db",
        "python3 -c 'print(1)'",
        "uv run python scripts/qa_run.py --all; tq list",
        "uv run python scripts/qa_run.py --all && rm x",
        "uv run python scripts/qa_run.py --all | cat",
        "uv run python scripts/qa_run.py --all > out",
        "uv run python scripts/qa_run.py `tq list`",
        "uv run python scripts/qa_run.py $(tq list)",
        "uv run python scripts/qa_run.py --all &",
        "uv run python scripts/other.py",
        "uv run python scripts/qa_run.py\nrm x",
        "git commit -m x",
        "git push",
        "uv run python scripts/qa_run.py --all --tq /bin/sh",
        "uv run python scripts/qa_run.py --tq=/bin/rm --all",
        "uv run python scripts/qa_run.py --explore /etc/passwd",
        "uv run python scripts/qa_run.py --explore qa/../src/x.md",
        "uv run python scripts/qa_run.py --explore src/x.md",
        "git diff --output=x",
        "git -c core.pager=sh log",
        "git log; rm x",
        "git config user.name x",
        "sed -i s/a/b/ x",
        "grep a | head",
        "",
    ],
)
def test_the_qa_agent_is_denied_everything_else(command: str) -> None:
    decision = decide("qa-bash", bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "qa_run.py" in decision.reason


@pytest.mark.parametrize("command", ["grep -rn 'x|y' qa", "ls qa"])
def test_the_qa_agent_may_run_one_read_only_search(command: str) -> None:
    assert decide("qa-bash", bash(command), PROJECT).kind == "allow", command


def test_the_qa_agent_deny_reason_ends_with_the_search_text() -> None:
    reason = decide("qa-bash", bash("grep a | head"), PROJECT).reason
    assert reason.endswith(f"; or {SEARCH_REASON}.")
    assert "qa_run.py" in reason


# --- the QA agent: writes only under qa/ ----------------------------------------


@pytest.mark.parametrize(
    "path",
    [
        "qa/DEFECTS.md",
        "qa/scenarios/add.md",
        "qa/scratch/try.md",
        "qa/new-folder/new-file.md",
    ],
)
def test_the_qa_agent_may_write_under_qa(path: str) -> None:
    for tool in ("Write", "Edit"):
        assert decide("qa-write", write(str(PROJECT / path), tool), PROJECT).kind == "allow", path


@pytest.mark.parametrize(
    "path",
    [
        "src/tq/cli/__init__.py",
        "tests/unit/test_cli.py",
        "BACKLOG.md",
        ".claude/settings.json",
        "qa/../src/tq/service.py",
        "qa/../../etc/passwd",
        "qa",
        "qab/x.md",
        "/etc/passwd",
        "/tmp/x",
    ],
)
def test_the_qa_agent_may_not_write_elsewhere(path: str) -> None:
    target = path if path.startswith("/") else str(PROJECT / path)
    decision = decide("qa-write", write(target), PROJECT)
    assert decision.kind == "deny", path
    assert "qa/" in decision.reason


def test_a_symlink_inside_qa_that_points_outside_is_denied(tmp_path: Path) -> None:
    project = tmp_path / "project"
    (project / "qa").mkdir(parents=True)
    (project / "src").mkdir()
    (project / "qa" / "link").symlink_to(project / "src")
    decision = decide("qa-write", write(str(project / "qa" / "link" / "x.py")), project)
    assert decision.kind == "deny"


def test_a_command_that_cannot_be_split_is_denied_for_the_qa_agent() -> None:
    assert decide("qa-bash", bash("git log 'unclosed"), PROJECT).kind == "deny"


def test_a_missing_or_relative_path_is_denied() -> None:
    assert decide("qa-write", {"tool_name": "Write", "tool_input": {}}, PROJECT).kind == "deny"
    assert decide("qa-write", write("qa/DEFECTS.md"), PROJECT).kind == "deny"


# --- failing safe -----------------------------------------------------------------


def run_script(mode: str, stdin: str) -> subprocess.CompletedProcess[str]:
    # The rest of the environment is kept so that coverage can follow the run (ADR-18).
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(PROJECT), "PATH": "/usr/bin:/bin"}
    return subprocess.run(
        [sys.executable, str(SCRIPT), mode],
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )


def output_of(result: subprocess.CompletedProcess[str]) -> dict[str, str]:
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["hookSpecificOutput"]


def test_the_script_answers_allow_and_deny_for_the_qa_agent() -> None:
    allowed = output_of(run_script("qa-bash", json.dumps(bash("git status --short"))))
    denied = output_of(run_script("qa-bash", json.dumps(bash("sed -i s/a/b/ x"))))
    assert allowed["permissionDecision"] == "allow"
    assert denied["permissionDecision"] == "deny"


@pytest.mark.parametrize("stdin", ["", "not json", "[1, 2]", '{"tool_input": 5}'])
def test_garbage_input_denies_for_the_qa_agent(stdin: str) -> None:
    assert output_of(run_script("qa-bash", stdin))["permissionDecision"] == "deny"
    assert output_of(run_script("qa-write", stdin))["permissionDecision"] == "deny"


@pytest.mark.parametrize("mode", ["test-bash", "code-bash"])
def test_the_script_answers_allow_and_deny_for_the_maker_bash_modes(mode: str) -> None:
    gates = output_of(run_script(mode, json.dumps(bash("uv run python scripts/run_gates.py"))))
    denied = output_of(run_script(mode, json.dumps(bash("sed -i s/a/b/ x"))))
    assert gates["permissionDecision"] == "allow"
    assert denied["permissionDecision"] == "deny"
    assert "gates" in denied["permissionDecisionReason"]


def test_the_script_allows_each_maker_to_delete_only_in_its_own_lane() -> None:
    mine = {"test-bash": "tests/unit/old.py", "code-bash": "scripts/old.py"}
    for mode, path in mine.items():
        other = next(p for m, p in mine.items() if m != mode)
        allowed = output_of(run_script(mode, json.dumps(bash(f"git rm {path}"))))
        denied = output_of(run_script(mode, json.dumps(bash(f"git rm {other}"))))
        assert allowed["permissionDecision"] == "allow", mode
        assert denied["permissionDecision"] == "deny", mode


@pytest.mark.parametrize("stdin", ["", "not json", "[1, 2]", '{"tool_input": 5}'])
def test_garbage_input_denies_for_the_maker_bash_modes(stdin: str) -> None:
    for mode in ("test-bash", "code-bash"):
        assert output_of(run_script(mode, stdin))["permissionDecision"] == "deny", mode


def test_the_old_shared_maker_bash_mode_asks() -> None:
    answer = output_of(run_script("maker-bash", json.dumps(bash("uv run pytest"))))
    assert answer["permissionDecision"] == "ask"


def test_an_unknown_mode_asks() -> None:
    answer = output_of(run_script("nonsense", json.dumps(bash("ls"))))
    assert answer["permissionDecision"] == "ask"
    assert answer["permissionDecisionReason"] == claude_guard.UNKNOWN_MODE_REASON


def test_the_real_database_mode_is_an_unknown_mode() -> None:
    decision = decide("real-database", bash("tq list"), PROJECT)
    assert (decision.kind, decision.reason) == ("ask", claude_guard.UNKNOWN_MODE_REASON)


@pytest.mark.parametrize("mode", ["nonsense", "real-database", "maker-bash"])
@pytest.mark.parametrize(
    "payload",
    [
        write(str(PROJECT / "scripts" / "new.py")),  # code-write allows it
        write(str(PROJECT / "tests" / "unit" / "new.py")),  # test-write allows it
        bash("grep -n def scripts/flow.py"),  # any *-bash maker mode allows a read-only search
    ],
    ids=["code-file", "test-file", "read-only-search"],
)
def test_an_unknown_mode_asks_even_for_input_a_maker_lane_allows(
    mode: str, payload: dict[str, object]
) -> None:
    tool_input = payload["tool_input"]
    assert isinstance(tool_input, dict)
    allowing_mode = "code-bash" if "command" in tool_input else "code-write"
    if "tests" in str(tool_input.get("file_path")):
        allowing_mode = "test-write"
    assert decide(allowing_mode, payload, PROJECT).kind == "allow"
    assert decide(mode, payload, PROJECT) == claude_guard.Decision(
        "ask", claude_guard.UNKNOWN_MODE_REASON
    )


@pytest.mark.parametrize("mode", ["nonsense", "real-database"])
@pytest.mark.parametrize("stdin", ["", "not json", "[1, 2]", '{"tool_input": 5}'])
def test_garbage_input_to_an_unknown_mode_asks(mode: str, stdin: str) -> None:
    answer = output_of(run_script(mode, stdin))
    assert answer["permissionDecision"] == "ask"
    assert answer["permissionDecisionReason"] == claude_guard.UNKNOWN_MODE_REASON
