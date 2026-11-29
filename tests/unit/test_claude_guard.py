"""Tests of the guard behind the Claude Code hooks: what asks, what is allowed, what is denied."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import claude_guard
import guard_shell
from claude_guard import decide
from guard_search import SEARCH_REASON
from guard_shell import runs_tq_without_sandbox

PROJECT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT / "scripts" / "claude_guard.py"


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A pinned home folder, so no test depends on the machine's home."""
    pinned = tmp_path / "home"
    pinned.mkdir()
    monkeypatch.setenv("HOME", str(pinned))
    return pinned


def sandbox_command(command: str, home: Path) -> str:
    """The command as the hook rewrites it, for the pinned ``home``."""
    return f"export XDG_DATA_HOME={home}/.local/share/tq-test\n{command}"


def rewrite_of(command: str) -> object:
    """The rewritten command of a ``real-database`` decision (checks the kind first)."""
    decision = decide("real-database", bash(command), PROJECT)
    assert decision.kind == "rewrite", command
    assert decision.updated_input is not None
    return decision.updated_input["command"]


def bash(command: str) -> dict[str, object]:
    return {"tool_name": "Bash", "tool_input": {"command": command}}


def write(file_path: str, tool: str = "Write") -> dict[str, object]:
    return {"tool_name": tool, "tool_input": {"file_path": file_path}}


# --- the project hook: ask before tq touches real data ------------------------


@pytest.mark.parametrize(
    "command",
    [
        "cat <<'EOF' > n.txt\nit's\nEOF\nuv run tq list",
        "echo it's; sudo tq list",
        "echo it's\nuvx tq list",
        "echo it's; env FOO=1 tq list",
        "echo it's; nice -n tq list",
        "echo it's; nohup tq list",
        "echo it's; time -p tq list",
        "echo it's; command tq list",
        "echo it's; exec tq list",
        "echo it's; builtin tq list",
        "echo it's; sudo -E nice --adjustment tq list",
        "echo it's; uv run --quiet tq list",
    ],
)
def test_a_wrapped_tq_in_a_command_that_cannot_be_split_is_rewritten(
    command: str, home: Path
) -> None:
    # F-02: the unsplittable fallback accepts wrapper words between the anchor and tq.
    assert rewrite_of(command) == sandbox_command(command, home), command


@pytest.mark.parametrize(
    "command",
    [
        "tq add x",
        "tq list",
        "tq --help",
        "uv run tq list",
        "uv run --quiet tq done 1",
        "uvx tq list",
        "cd /somewhere && tq done 1",
        "echo hi; tq rm 1",
        "false || tq restore 1",
        "ls | tq add y",
        "sudo tq list",
        "time tq list",
        "env FOO=1 tq list",
        "FOO=1 tq list",
        "/home/me/.local/bin/tq list",
        "x=$(tq list)",
        "echo `tq list`",
        "(tq list)",
        "python3 -c 'from tq.cli import run; run()'",
        "python3 -m tq",
        "tq add 'unbalanced",
    ],
)
def test_running_tq_without_a_data_directory_is_rewritten(command: str, home: Path) -> None:
    assert rewrite_of(command) == sandbox_command(command, home), command


@pytest.mark.parametrize(
    "command",
    [
        'grep -r "tq add" src',
        'git commit -m "tq add; tq list"',
        "uv run pytest tests/unit",
        "echo tq",
        "ls ~/.local/share/tq",
        "cat README.md",
        "uv run python scripts/qa_run.py --all",
        "uv run ruff check",
        "openspec validate --all",
        "tqdm --version",
        "",
    ],
)
def test_commands_that_do_not_run_tq_are_left_alone(command: str) -> None:
    assert decide("real-database", bash(command), PROJECT).kind == "none", command


# A command that cannot be split (an unbalanced quote) asks only when tq is a command word
# (design part 4b): at a line start, after ; && | ( a backtick or $(, with a path prefix, or
# after assignments. Each command below has an unclosed quote.
@pytest.mark.parametrize(
    "command",
    [
        "tq add 'unbalanced",
        "  tq add 'unbalanced",
        "echo hi; tq add 'unbalanced",
        "false && tq add 'unbalanced",
        "ls | tq add 'unbalanced",
        "(tq add 'unbalanced",
        "echo `tq add 'unbalanced",
        "x=$(tq add 'unbalanced",
        "/home/me/.local/bin/tq add 'unbalanced",
        "FOO=1 BAR=2 tq add 'unbalanced",
        "echo it's\ntq list",
        "cat <<'EOF'\nit's a note\nEOF\n  tq add x",
        "echo it's\nFOO=1 tq list",
        "tq",
        "echo 'x\ntq",
        "python3 -c 'import tq.cli; run('",
        "echo it's; python3 -m tq",
        "echo it's; python3 -m tq list",
    ],
)
def test_an_unsplittable_command_that_runs_tq_as_a_command_is_rewritten(
    command: str, home: Path
) -> None:
    assert rewrite_of(command) == sandbox_command(command, home), command


HEREDOC = "cat > src/tq/cli/x.py <<'EOF'\nit's the file\nsee src/tq/\nfrom tq import y\nEOF"


@pytest.mark.parametrize(
    "command",
    [
        "cat src/tq/cli/x.py 'unbalanced",
        "ls src/tq 'unbalanced",
        "ls ~/.local/share/tq 'unbalanced",
        "tqdm --version 'unbalanced",
        "echo see tq add 'unbalanced",
        "echo it's tq",
        "git add src/tq/ && echo it's",
        "echo mytq 'unbalanced",
        HEREDOC,
    ],
)
def test_an_unsplittable_command_that_only_names_tq_does_not_ask(command: str) -> None:
    assert decide("real-database", bash(command), PROJECT).kind == "none", command


@pytest.mark.parametrize(
    ("command", "runs_tq"),
    [
        ("cat > notes.md <<'EOF'\ntq add milk\nit's here\nEOF", False),
        ("cat > notes.md <<EOF\ntq list\nEOF\ntq list", True),
        ("bash <<'EOF'\ntq list\nEOF", True),
        ('uv run python - <<\'EOF\'\nimport subprocess; subprocess.run(["tq", "list"])\nEOF', True),
        ("python3 - <<'EOF'\nprint(\"every tq run\")\nEOF", False),
        ("python3 -c 'x = \"see tq here\"'", False),
        ("python3 -c 'import tq'", True),
        ("git commit -m \"$(cat <<'EOF'\nRun tq list to see it\nEOF\n)\"", False),
        ("echo 'tq list'", False),
        ('echo "tq list"', False),
        ("grep -n 'tq add' README.md", False),
        ("bash -c 'tq list'", True),
        ('sh -c "cd /x && tq list"', True),
        ("eval 'tq list'", True),
        ("python3 -c 'import subprocess; subprocess.run([\"tq\"])'", True),
        ("python3 -c 'print(\"src/tq/x.py\")'", False),
        ('echo "$(tq list)"', True),
        ("echo '$(tq list)'", False),
        ('echo "today: `tq list`"', True),
        (r'echo "today: \`tq list\`"', False),
        ("ls | xargs -n1 tq rm", True),
        ("timeout 5 tq list", True),
        (r"find . -name x -exec tq list \;", True),
        ("XDG_DATA_HOME=/tmp/x bash -c 'tq list'", False),
        # the edge rows of D3
        ('cat <<EOF "unclosed\ntq list\nEOF', True),
        ("cat > f <<-EOF\n\ttq list\n\tEOF\necho done", False),
        ('echo "a <<EOF"\ntq list', True),
        ('echo "$( (tq list) )"', True),
        ('echo "$(tq list"', True),
        ('echo "`tq list"', True),
        ("FOO=1", False),
        ("bash -x script.sh", False),
        ("bash -x -c 'tq list'", True),
        ("bash -lc 'tq list'", True),
        ("bash -c", False),
        ("timeout 5", False),
        ("xargs -n 1 tq rm", True),
        ("timeout -s KILL 5 tq list", True),
        # corrected during apply (F-01 to F-04)
        ("cat > f <<EOF\ntoday: $(tq list)\nEOF", True),
        ("cat > f <<EOF\ntoday: `tq list`\nEOF", True),
        ("cat > f <<'EOF'\ntoday: $(tq list)\nEOF", False),
        ('cat > f <<"EOF"\ntoday: $(tq list)\nEOF', False),
        ("# note\ntq list", True),
        ("echo a#b; tq list", True),
        ("timeout --signal KILL 5 tq list", True),
        ("xargs --max-args 1 tq rm", True),
        ("nice -n 10 tq list", True),
        ("sudo -u me tq list", True),
        ("env -u HOME tq list", True),
        ("exec -a name tq list", True),
        (r"find . -execdir tq list \;", True),
        (r"find . -ok tq rm {} \;", True),
        (r"find . -okdir tq rm {} \;", True),
        # corrected again after the G2 report (F-10, F-11)
        ("cat > notes.md <<EOF\nIt's done: $(tq list)\nEOF", True),
        ("cat > f <<EOF\necho '$(tq list)'\nEOF", True),
        ("cat > f <<EOF\nIt's done: \\$(tq list)\nEOF", False),
        ("tq list  # not XDG_DATA_HOME=/tmp/x", True),
        ("XDG_DATA_HOME=/tmp/x tq list  # sandboxed", False),
    ],
)
def test_the_real_data_guard_reads_quoted_text_and_here_documents_as_data(
    command: str, runs_tq: bool
) -> None:
    assert runs_tq_without_sandbox(command) is runs_tq, command


def test_a_python_string_that_runs_tq_is_rewritten(home: Path) -> None:
    command = "python3 - <<'EOF'\nimport os; os.system(\"uv run tq list\")\nEOF"
    assert rewrite_of(command) == sandbox_command(command, home)


def test_other_tools_are_left_alone_by_the_project_hook() -> None:
    assert decide("real-database", write("/x/y"), PROJECT).kind == "none"


def test_the_real_home_reason_names_the_real_data_directory() -> None:
    reason = claude_guard.REAL_HOME_REASON
    assert "~/.local/share/tq/tq.db" in reason
    assert "~/.local/share/tq-test/tq/tq.db" in reason


# --- the project hook: tq runs against a test database ----------------------------


def test_the_sandbox_data_home_is_under_the_home(home: Path) -> None:
    assert claude_guard.sandbox_data_home() == home / ".local" / "share" / "tq-test"


def test_sandboxed_puts_an_export_line_in_front(tmp_path: Path) -> None:
    assert (
        claude_guard.sandboxed("tq list", tmp_path) == f"export XDG_DATA_HOME={tmp_path}\ntq list"
    )


def test_sandboxed_quotes_a_data_home_with_a_space(tmp_path: Path) -> None:
    spaced = tmp_path / "my home"
    assert claude_guard.sandboxed("tq list", spaced) == f"export XDG_DATA_HOME='{spaced}'\ntq list"


def test_the_rewrite_keeps_the_other_tool_input_fields(home: Path) -> None:
    payload = {
        "tool_name": "Bash",
        "tool_input": {"command": "tq list", "description": "list", "timeout": 5000},
    }
    decision = decide("real-database", payload, PROJECT)
    assert decision.kind == "rewrite"
    assert decision.updated_input == {
        "command": sandbox_command("tq list", home),
        "description": "list",
        "timeout": 5000,
    }


@pytest.mark.parametrize(
    "command",
    [
        "XDG_DATA_HOME= tq list",
        "XDG_DATA_HOME='' tq list",
        'XDG_DATA_HOME="" tq list',
        "XDG_DATA_HOME=~/.local/share tq list",
        "XDG_DATA_HOME=$HOME/.local/share tq list",
        "XDG_DATA_HOME=${HOME}/.local/share tq list",
        "XDG_DATA_HOME=@HOME@/.local/share tq list",
        "XDG_DATA_HOME=@HOME@/.local/share/ tq list",
        "XDG_DATA_HOME='@HOME@/.local/share' tq list",
        'XDG_DATA_HOME="$HOME/.local/share" tq list',
        "export XDG_DATA_HOME=@HOME@/.local/share\ntq list",
        "export XDG_DATA_HOME=~/.local/share; tq list",
        "unset XDG_DATA_HOME; tq list",
        "env -u XDG_DATA_HOME tq list",
        "env --unset=XDG_DATA_HOME tq list",
        'env -i HOME="$HOME" PATH="$PATH" tq list',
        "env --ignore-environment tq list",
        "export -n XDG_DATA_HOME; tq list",
        'unset "XDG_DATA_HOME"; tq list',
        "unset 'XDG_DATA_HOME'; tq list",
        "declare +x XDG_DATA_HOME; tq list",
        "typeset +x XDG_DATA_HOME; tq list",
        "python3 - <<'EOF'\nimport subprocess\n"
        'subprocess.run(["tq", "list"], env={"PATH": "/usr/bin"})\nEOF',
        'XDG_DATA_HOME="~/.local/share/tq-test" tq list',
        "XDG_DATA_HOME=data tq list",
        'XDG_DATA_HOME="$HOME"/.local/share tq list',
        'env "XDG_DATA_HOME=$HOME/.local/share" tq list',
        'env "XDG_DATA_HOME=~/.local/share/tq-test" tq list',
        "XDG_DATA_HOME= bash -c 'tq list'",
        "XDG_DATA_HOME=~/.local/share&&tq list",
        "unset -v XDG_DATA_HOME; tq list",
        "unset XDG_CONFIG_HOME XDG_DATA_HOME; tq list",
    ],
)
def test_a_command_that_points_tq_at_the_real_data_asks(command: str, home: Path) -> None:
    command = command.replace("@HOME@", str(home))
    decision = decide("real-database", bash(command), PROJECT)
    assert decision.kind == "ask", command
    assert decision.reason == claude_guard.REAL_HOME_REASON


@pytest.mark.parametrize(
    "command",
    [
        "XDG_DATA_HOME=~/.local/share/tq-test tq list",
        "XDG_DATA_HOME=@HOME@/.local/share/tq-test tq list",
        "XDG_DATA_HOME=$(mktemp -d) tq list",
        "XDG_DATA_HOME=/tmp/x tq list",
        'XDG_DATA_HOME="/tmp/a b" tq list',
        "XDG_DATA_HOME=$D tq list",
        "XDG_DATA_HOME=/tmp/x uv run tq add y",
        "export XDG_DATA_HOME=/tmp/x; tq list",
        "env XDG_DATA_HOME=/tmp/x tq list",
        "cd /x && XDG_DATA_HOME=/tmp/x tq done 1",
        "tq list; export XDG_DATA_HOME=/tmp/x",
    ],
)
def test_a_command_with_its_own_data_home_is_still_rewritten(command: str, home: Path) -> None:
    command = command.replace("@HOME@", str(home))
    assert rewrite_of(command) == sandbox_command(command, home), command


def test_runs_tq_whatever_data_home_the_command_sets() -> None:
    for command in [
        "tq list",
        "XDG_DATA_HOME=/tmp/x tq list",
        "tq list; export XDG_DATA_HOME=/tmp/x",
    ]:
        assert guard_shell.runs_tq(command), command
    for command in ["ls", 'grep -r "tq add" src', "uv run pytest 'tests/x.py::t[tq list]'"]:
        assert not guard_shell.runs_tq(command), command


@pytest.mark.parametrize(
    "command",
    ['echo "$XDG_DATA_HOME"; tq list', "echo ${XDG_DATA_HOME}; tq list"],
)
def test_a_command_that_only_reads_the_data_home_is_rewritten(command: str, home: Path) -> None:
    assert rewrite_of(command) == sandbox_command(command, home), command


@pytest.mark.parametrize(
    "command",
    [
        "uv run pytest 'tests/unit/test_x.py::test_y[unset XDG_DATA_HOME; tq list]'",
        "git commit -m 'XDG_DATA_HOME= tq list'",
    ],
)
def test_quoted_text_holding_a_real_data_command_neither_asks_nor_rewrites(
    command: str, home: Path
) -> None:
    assert decide("real-database", bash(command), PROJECT).kind == "none", command


@pytest.mark.parametrize(
    "command",
    [
        "XDG_DATA_HOME=~/.local/share ls",
        "unset XDG_DATA_HOME; ls",
        "env -u XDG_DATA_HOME ls",
    ],
)
def test_a_real_home_assignment_in_a_command_without_tq_is_left_alone(command: str) -> None:
    assert decide("real-database", bash(command), PROJECT).kind == "none", command


def test_points_tq_at_real_data_reads_the_forms(tmp_path: Path) -> None:
    assert guard_shell.points_tq_at_real_data("XDG_DATA_HOME= tq list", tmp_path)
    assert guard_shell.points_tq_at_real_data(
        f"XDG_DATA_HOME={tmp_path}/.local/share tq list", tmp_path
    )
    assert guard_shell.points_tq_at_real_data("env -uXDG_DATA_HOME tq list", tmp_path)
    assert not guard_shell.points_tq_at_real_data("XDG_DATA_HOME=/tmp/x tq list", tmp_path)
    assert not guard_shell.points_tq_at_real_data("tq list", tmp_path)


def test_a_rewritten_command_runs_with_the_test_data_home(home: Path, tmp_path: Path) -> None:
    data_home = claude_guard.sandbox_data_home()
    command = "cat > /dev/null <<'EOF'\nnote\nEOF\ncd /\nprintenv XDG_DATA_HOME"
    result = subprocess.run(
        ["bash", "-c", claude_guard.sandboxed(command, data_home)],
        capture_output=True,
        text=True,
        check=False,
        cwd=tmp_path,
        env={k: v for k, v in os.environ.items() if k != "XDG_DATA_HOME"},
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == f"{data_home}\n"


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


def run_script(mode: str, stdin: str, home: Path | None = None) -> subprocess.CompletedProcess[str]:
    # The rest of the environment is kept so that coverage can follow the run (ADR-18).
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(PROJECT), "PATH": "/usr/bin:/bin"}
    if home is not None:
        env["HOME"] = str(home)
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


def test_the_script_prints_the_rewrite_in_the_documented_shape(home: Path) -> None:
    result = run_script("real-database", json.dumps(bash("tq list")), home)
    assert result.returncode == 0, result.stderr
    answer = json.loads(result.stdout)["hookSpecificOutput"]
    assert answer == {
        "hookEventName": "PreToolUse",
        "updatedInput": {"command": sandbox_command("tq list", home)},
    }


def test_the_script_prints_the_real_home_ask_in_the_documented_shape(home: Path) -> None:
    command = "XDG_DATA_HOME= tq list"
    answer = output_of(run_script("real-database", json.dumps(bash(command)), home))
    assert answer["hookEventName"] == "PreToolUse"
    assert answer["permissionDecision"] == "ask"
    assert answer["permissionDecisionReason"] == claude_guard.REAL_HOME_REASON


def test_the_script_says_nothing_when_there_is_nothing_to_decide() -> None:
    result = run_script("real-database", json.dumps(bash("ls")))
    assert (result.returncode, result.stdout) == (0, "")


def test_the_script_answers_allow_and_deny_for_the_qa_agent() -> None:
    allowed = output_of(run_script("qa-bash", json.dumps(bash("git status --short"))))
    denied = output_of(run_script("qa-bash", json.dumps(bash("sed -i s/a/b/ x"))))
    assert allowed["permissionDecision"] == "allow"
    assert denied["permissionDecision"] == "deny"


@pytest.mark.parametrize("stdin", ["", "not json", "[1, 2]", '{"tool_input": 5}'])
def test_garbage_input_asks_for_the_project_hook_and_denies_for_the_agent(stdin: str) -> None:
    assert output_of(run_script("real-database", stdin))["permissionDecision"] == "ask"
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
    assert output_of(run_script("nonsense", json.dumps(bash("ls"))))["permissionDecision"] == "ask"
