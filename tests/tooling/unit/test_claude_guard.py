"""Tests of the guard behind the Claude Code hooks: what asks, what is allowed, what is denied."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import claude_guard
from claude_guard import decide
from guard_makers import REASONS
from guard_search import SEARCH_REASON
from support.hook_payloads import PROJECT, bash, write

SCRIPT = PROJECT / "scripts" / "claude_guard.py"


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


@pytest.mark.parametrize(
    "command", ["git ls-files qa", "git ls-files -z --others --exclude-standard"]
)
def test_the_qa_agent_may_list_files_with_git(command: str) -> None:
    assert decide("qa-bash", bash(command), PROJECT).kind == "allow", command


def test_the_qa_agent_may_not_redirect_a_file_listing() -> None:
    assert decide("qa-bash", bash("git ls-files qa > x"), PROJECT).kind == "deny"


def test_the_qa_deny_reason_lists_ls_files_among_the_git_commands() -> None:
    assert "(diff, log, ls-files, show, status)" in claude_guard.QA_BASH_REASON


def test_the_qa_agent_may_run_one_read_only_search() -> None:
    assert decide("qa-bash", bash("grep -rn 'x|y' qa"), PROJECT).kind == "allow"


@pytest.mark.parametrize(
    "command",
    [
        "rtk uv run python scripts/qa_run.py --check-log",
        "rtk bypass git status",
        "rtk grep -rn x qa",
    ],
)
def test_the_qa_agent_may_run_a_command_with_an_rtk_prefix(command: str) -> None:
    assert decide("qa-bash", bash(command), PROJECT).kind == "allow", command


@pytest.mark.parametrize(
    "command",
    [
        "rtk recall foo",
        "rtk proxy uv run pytest",
        "rtk",
        "rtk bypass",
        "rtk rtk git status",
        "rtk bypass rtk git status",
        "echo rtk git status",
        "RTK git status",
        "rtk uv run python scripts/qa_run.py --tq x",
        "rtk git status | tail -5",
        "rtk grep -rn x qa --pre=rm",
        "rtk grep x tests --hostname-bin=sh",
        "git rtk status",
        "rtkgit status",
    ],
)
def test_the_qa_agent_is_denied_a_wrong_rtk_prefix(command: str) -> None:
    assert decide("qa-bash", bash(command), PROJECT).kind == "deny", command


def test_the_qa_agent_may_run_rtk_after_uv_run() -> None:
    command = "uv run rtk python scripts/qa_run.py --check-log"
    assert decide("qa-bash", bash(command), PROJECT).kind == "allow"


@pytest.mark.parametrize(
    "command",
    [
        "uv run rtk",
        "uv run rtk recall foo",
        "uv run rtk rtk python scripts/qa_run.py --check-log",
        "uv run rtk python scripts/qa_run.py --check-log | tail -5",
        "rtk uv run rtk python scripts/qa_run.py --check-log",
        "uv run rtk python scripts/qa_run.py --tq x",
    ],
)
def test_the_qa_agent_is_denied_a_wrong_rtk_after_uv_run(command: str) -> None:
    assert decide("qa-bash", bash(command), PROJECT).kind == "deny", command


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
    assert decide("qa-write", write(str(PROJECT / path)), PROJECT).kind == "allow", path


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


@pytest.mark.parametrize("mode", ["qa-bash", "qa-write", "test-bash", "code-bash"])
def test_input_that_is_not_json_denies_in_every_mode(mode: str) -> None:
    assert output_of(run_script(mode, "not json"))["permissionDecision"] == "deny"


def test_an_empty_input_denies_for_the_qa_agent() -> None:
    assert output_of(run_script("qa-bash", ""))["permissionDecision"] == "deny"


@pytest.mark.parametrize("mode", ["qa-bash", "qa-write", "test-bash", "code-bash"])
@pytest.mark.parametrize("payload", [[1, 2], {"tool_input": 5}])
def test_a_payload_of_the_wrong_shape_is_denied_in_every_mode(mode: str, payload: object) -> None:
    assert decide(mode, payload, PROJECT).kind == "deny"


@pytest.mark.parametrize("mode", ["test-bash", "code-bash"])
def test_the_script_answers_allow_and_deny_for_the_maker_bash_modes(mode: str) -> None:
    gates = output_of(run_script(mode, json.dumps(bash("uv run python scripts/run_gates.py"))))
    denied = output_of(run_script(mode, json.dumps(bash("sed -i s/a/b/ x"))))
    assert gates["permissionDecision"] == "allow"
    assert denied["permissionDecision"] == "deny"
    assert denied["permissionDecisionReason"] == REASONS[mode]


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
        write(str(PROJECT / "src" / "tq" / "new.py")),  # code-write allows it (D1)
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
def test_input_that_is_not_json_to_an_unknown_mode_asks(mode: str) -> None:
    answer = output_of(run_script(mode, "not json"))
    assert answer["permissionDecision"] == "ask"
    assert answer["permissionDecisionReason"] == claude_guard.UNKNOWN_MODE_REASON


@pytest.mark.parametrize("mode", ["nonsense", "real-database"])
@pytest.mark.parametrize("payload", [[1, 2], {"tool_input": 5}])
def test_a_payload_of_the_wrong_shape_to_an_unknown_mode_asks(mode: str, payload: object) -> None:
    assert decide(mode, payload, PROJECT) == claude_guard.Decision(
        "ask", claude_guard.UNKNOWN_MODE_REASON
    )


# --- D2: the devops engineer's modes through the hook's JSON ---------------------------------


def test_the_script_answers_allow_and_deny_for_ops_write() -> None:
    target = str(PROJECT / "scripts" / "new_tool.py")
    guard = str(PROJECT / "scripts" / "guard_makers.py")
    allowed = output_of(run_script("ops-write", json.dumps(write(target))))
    denied = output_of(run_script("ops-write", json.dumps(write(guard))))
    assert allowed["permissionDecision"] == "allow"
    assert denied["permissionDecision"] == "deny"
    assert denied["permissionDecisionReason"].startswith("The devops engineer may only write")


def test_the_script_answers_allow_and_deny_for_ops_bash() -> None:
    allowed = output_of(run_script("ops-bash", json.dumps(bash("uv sync --frozen"))))
    denied = output_of(run_script("ops-bash", json.dumps(bash("uv add requests"))))
    assert allowed["permissionDecision"] == "allow"
    assert denied["permissionDecision"] == "deny"
    assert denied["permissionDecisionReason"].startswith("The devops engineer may only run")


def test_the_script_answers_allow_and_deny_for_draft_write() -> None:
    target = str(PROJECT / "openspec" / "changes" / "x" / "proposal.md")
    archive = str(PROJECT / "openspec" / "changes" / "archive" / "x.md")
    allowed = output_of(run_script("draft-write", json.dumps(write(target))))
    denied = output_of(run_script("draft-write", json.dumps(write(archive))))
    assert allowed["permissionDecision"] == "allow"
    assert denied["permissionDecision"] == "deny"
    assert denied["permissionDecisionReason"].startswith("The drafter may only write")


def test_the_script_answers_allow_and_deny_for_draft_bash() -> None:
    allowed = output_of(run_script("draft-bash", json.dumps(bash("openspec list --json"))))
    denied = output_of(run_script("draft-bash", json.dumps(bash("openspec archive x"))))
    assert allowed["permissionDecision"] == "allow"
    assert denied["permissionDecision"] == "deny"
    assert denied["permissionDecisionReason"].startswith("The drafter may only run")


def test_decide_routes_the_draft_modes() -> None:
    assert decide("draft-bash", bash("git status"), PROJECT).kind == "allow"
    deny = decide("draft-bash", bash("tq list"), PROJECT)
    assert deny.kind == "deny"
    assert deny.reason.startswith("The drafter may only run")
    assert decide("draft-write", write(str(PROJECT / "PLAN.md")), PROJECT).kind == "allow"
    assert decide("draft-write", write(str(PROJECT / "README.md")), PROJECT).kind == "deny"


@pytest.mark.parametrize("mode", ["draft-write", "draft-bash"])
@pytest.mark.parametrize("payload", [[1, 2], {"tool_input": 5}])
def test_a_payload_of_the_wrong_shape_is_denied_in_the_draft_modes(
    mode: str, payload: object
) -> None:
    decision = decide(mode, payload, PROJECT)
    assert decision.kind == "deny"
    assert decision.reason.startswith("The drafter may only")


def test_decide_routes_the_ops_modes() -> None:
    assert decide("ops-bash", bash("ps aux"), PROJECT).kind == "allow"
    assert decide("ops-bash", bash("tq list"), PROJECT).kind == "deny"
    assert decide("ops-write", write(str(PROJECT / "pyproject.toml")), PROJECT).kind == "allow"
    assert decide("ops-write", write(str(PROJECT / "README.md")), PROJECT).kind == "deny"
