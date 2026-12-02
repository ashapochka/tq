"""Tests of the QA runner's terminal, task-count, damaged-database, no-enter, link and fake
PowerShell directives, and of the ``<DIGITS:n>`` token."""

import os
import re
import sqlite3
import stat
import sys
import threading
import time
from pathlib import Path

import pytest

from qa_lib.expand import expand_command, expand_digits
from qa_lib.locations import database_path
from qa_lib.matching import match_lines
from qa_lib.model import ScenarioError
from qa_lib.sandbox import build_env, created_under_mnt, data_home, destroy, prepare
from qa_lib.transcript import parse_scenarios
from support.qa_fakes import fake_command, run_one, scenario

FAKE_TQ = """\
#!{python}
import os, shutil, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
if args[:1] == ["echo"]:
    print(" ".join(args[1:]))
elif args[:1] == ["isatty"]:
    print(sys.stdin.isatty(), sys.stdout.isatty())
elif args[:1] == ["typed"]:
    print(repr(sys.stdin.read()))
elif args[:1] == ["powershell"]:
    found = shutil.which("powershell.exe")
    first = Path(os.environ["PATH"].split(os.pathsep)[0])
    print(Path(found).name if found else None)
    print(os.access(first / "powershell.exe", os.X_OK))
    done = subprocess.run(["powershell.exe"], input="x", capture_output=True, text=True)
    print(done.returncode)
    print(repr(done.stderr.strip()))
"""


@pytest.fixture
def tq(tmp_path: Path) -> Path:
    return fake_command(tmp_path / "fake-tq", FAKE_TQ)


FAILING_TQ = """\
#!{python}
import sys

print("tq: disk is full", file=sys.stderr)
sys.exit(1)
"""

QUIET_TQ = """\
#!{python}
import time

time.sleep(30)
"""


@pytest.fixture
def failing_tq(tmp_path: Path) -> Path:
    return fake_command(tmp_path / "failing-tq", FAILING_TQ)


@pytest.fixture
def real_tq() -> Path:
    """The installed ``tq`` of this environment."""
    return Path(sys.executable).parent / "tq"


def prepared(text: str, tmp_path: Path, tq: Path) -> tuple[Path, Path]:
    """Prepare the sandbox of ``text`` under ``tmp_path / "root"``; return (root, data)."""
    root = tmp_path / "root"
    root.mkdir()
    parsed = scenario(text)
    data = data_home(root, parsed)
    prepare(parsed, data, tq, build_env(root, data, {}))
    return root, data


# --- parsing ----------------------------------------------------------------------------------


def test_tty_marks_only_the_next_command() -> None:
    first, second = scenario("@tty\n$ tq list\n$ tq list\n").commands
    assert first.tty is True
    assert second.tty is False


def test_a_command_without_tty_has_none() -> None:
    (command,) = scenario("$ tq list\n").commands
    assert command.tty is False


def test_db_tasks_holds_its_count() -> None:
    parsed = scenario("@db tasks 1000\n$ tq list\n")
    assert parsed.db == "tasks"
    assert parsed.db_tasks == 1000


def test_db_damaged_is_a_kind() -> None:
    assert scenario("@db damaged\n$ tq list\n").db == "damaged"


def test_the_new_flags_default_to_off() -> None:
    parsed = scenario("$ tq list\n")
    assert parsed.db_tasks == 0
    assert parsed.noenter is False
    assert parsed.data_link_to_mnt is False
    assert parsed.fake_powershell is None


def test_noenter_and_data_link_to_mnt_set_their_flags() -> None:
    assert scenario("@data-link-to-mnt\n$ tq list\n").data_link_to_mnt is True
    assert scenario("@noenter\n$ tq list\n").noenter is True


def test_fake_powershell_gives_ok_or_fail() -> None:
    assert scenario("@fake-powershell\n$ tq list\n").fake_powershell == "ok"
    assert scenario("@fake-powershell fail\n$ tq list\n").fake_powershell == "fail"


@pytest.mark.parametrize(
    "line",
    [
        "@db tasks",
        "@db tasks 0",
        "@db tasks x",
        "@tty yes",
        "@noenter yes",
        "@data-link-to-mnt yes",
        "@fake-powershell maybe",
    ],
)
def test_a_bad_value_of_a_new_directive_is_unknown(line: str) -> None:
    with pytest.raises(ScenarioError, match=r"t\.md:2: unknown directive or bad value"):
        scenario(f"{line}\n$ tq list\n")


@pytest.mark.parametrize("other", ["@db new", "@readonly", "@noenter", "@data-link-to-mnt"])
@pytest.mark.parametrize("order", ["before", "after"])
def test_data_under_mnt_clashes_with_the_four_others(other: str, order: str) -> None:
    lines = ["@data-under-mnt", other] if order == "before" else [other, "@data-under-mnt"]
    text = "\n".join(lines) + "\n$ tq list\n"
    message = (
        "t.md:1: @data-under-mnt cannot be combined with "
        "@db, @readonly, @noenter or @data-link-to-mnt"
    )
    with pytest.raises(ScenarioError, match=re.escape(message)):
        scenario(text)


@pytest.mark.parametrize("other", ["@db new", "@readonly", "@noenter"])
@pytest.mark.parametrize("order", ["before", "after"])
def test_data_link_to_mnt_clashes_with_the_three_others(other: str, order: str) -> None:
    lines = ["@data-link-to-mnt", other] if order == "before" else [other, "@data-link-to-mnt"]
    text = "\n".join(lines) + "\n$ tq list\n"
    message = "t.md:1: @data-link-to-mnt cannot be combined with @db, @readonly or @noenter"
    with pytest.raises(ScenarioError, match=re.escape(message)):
        scenario(text)


@pytest.mark.parametrize("other", ["@parallel 2", "@stdout-closed"])
@pytest.mark.parametrize("order", ["before", "after"])
def test_tty_clashes_with_parallel_and_stdout_closed(other: str, order: str) -> None:
    lines = ["@tty", other] if order == "before" else [other, "@tty"]
    text = "\n".join(lines) + "\n$ tq add a\n$ tq add b\n"
    message = "t.md:4: @tty cannot apply to a command run with @parallel or @stdout-closed"
    with pytest.raises(ScenarioError, match=re.escape(message)):
        scenario(text)


# --- expand_command ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("add <DIGITS:1>", "add 1"),
        ("add <DIGITS:5>", "add 10000"),
        ("add <RANGE:1-3>", "add 1 2 3"),
        ("<RANGE:1-2> <DIGITS:3>", "1 2 100"),
        ("plain", "plain"),
    ],
)
def test_expand_command_expands_ranges_and_digits(text: str, expected: str) -> None:
    assert expand_command(text) == expected


def test_a_run_of_zero_digits_is_an_error() -> None:
    with pytest.raises(
        ScenarioError, match=re.escape("digits <DIGITS:0> needs at least one digit")
    ):
        expand_command("add <DIGITS:0>")


@pytest.mark.parametrize("token", ["<DIGITS:0>", "<RANGE:4-1>"])
def test_a_bad_token_is_refused_when_the_file_is_read(token: str) -> None:
    text = f"## QA-001 T [x]\n$ tq undo {token}\n"
    with pytest.raises(ScenarioError, match=r"t\.md:2"):
        parse_scenarios(text, "t.md")


# --- @tty -------------------------------------------------------------------------------------


def test_a_tty_command_has_a_terminal_on_input_and_captured_output(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("@tty\n$ tq isatty\nTrue False\n", tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_command_without_tty_has_no_terminal(tq: Path, tmp_path: Path) -> None:
    result = run_one("$ tq isatty\nFalse False\n", tq, tmp_path)
    assert result.status == "PASS", result.message


def test_typed_text_reaches_a_tty_command_and_ctrl_d_ends_input(tq: Path, tmp_path: Path) -> None:
    text = "@tty\n@stdin hello\\n\\x04\n$ tq typed\n'hello\\n'\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_tty_command_without_input_ends_without_hanging(tq: Path, tmp_path: Path) -> None:
    result = run_one("@tty\n$ tq echo done\ndone\n", tq, tmp_path, timeout=10)
    assert result.status == "PASS", result.message


def test_a_tty_command_that_never_reads_a_long_stdin_ends_at_the_timeout(tmp_path: Path) -> None:
    quiet = fake_command(tmp_path / "quiet-tq", QUIET_TQ)
    text = f"@tty\n@stdin {'a' * 100_000}\n$ tq wait\n"
    done: list[str] = []

    def work() -> None:
        done.append(run_one(text, quiet, tmp_path, timeout=3).status)

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(20)
    assert not thread.is_alive(), "the runner is blocked writing the typed text"
    assert done == ["FAIL"]


def test_a_tty_run_leaves_no_file_descriptor_open(tq: Path, tmp_path: Path) -> None:
    before = len(os.listdir("/proc/self/fd"))
    result = run_one("@tty\n$ tq echo done\ndone\n", tq, tmp_path)
    assert result.status == "PASS", result.message
    assert len(os.listdir("/proc/self/fd")) == before


# --- @db tasks and @db damaged ----------------------------------------------------------------


def test_db_tasks_leaves_exactly_that_many_active_tasks(tmp_path: Path, real_tq: Path) -> None:
    started = time.monotonic()
    _root, data = prepared("@db tasks 1000\n$ tq list\n", tmp_path, real_tq)
    assert time.monotonic() - started < 5
    connection = sqlite3.connect(database_path(data))
    try:
        rows = connection.execute(
            "SELECT id, title FROM tasks WHERE completed_utc IS NULL AND removed_utc IS NULL "
            "ORDER BY id"
        ).fetchall()
    finally:
        connection.close()
    assert rows == [(n, f"task {n}") for n in range(1, 1001)]


@pytest.mark.parametrize("line", ["@db tasks 3", "@db damaged"])
def test_a_failing_tq_add_in_db_set_up_is_a_fail_not_a_crash(
    line: str, failing_tq: Path, tmp_path: Path
) -> None:
    result = run_one(f"{line}\n$ tq list\n", failing_tq, tmp_path)
    assert result.status == "FAIL"
    expected = "@db set-up: tq add task 1 failed with exit status 1: tq: disk is full"
    assert expected in result.message


def test_a_tq_add_that_hangs_in_db_set_up_is_a_fail_not_a_crash(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("qa_lib.seeding.SETUP_TIMEOUT", 0.5, raising=False)
    slow_tq = fake_command(tmp_path / "slow-tq", QUIET_TQ)
    result = run_one("@db tasks 3\n$ tq list\n", slow_tq, tmp_path)
    assert result.status == "FAIL"
    assert "@db set-up: tq add task 1 timed out after" in result.message


def test_db_damaged_leaves_a_tasks_table_that_cannot_be_read(tmp_path: Path, real_tq: Path) -> None:
    _root, data = prepared("@db damaged\n$ tq list\n", tmp_path, real_tq)
    connection = sqlite3.connect(database_path(data))
    try:
        with pytest.raises(sqlite3.DatabaseError):
            connection.execute("SELECT * FROM tasks").fetchall()
    finally:
        connection.close()


# --- @noenter ---------------------------------------------------------------------------------


def test_noenter_leaves_the_data_folder_without_search_permission(
    tmp_path: Path, real_tq: Path
) -> None:
    _root, data = prepared("@noenter\n@db new\n$ tq list\n", tmp_path, real_tq)
    try:
        assert stat.S_IMODE(data.stat().st_mode) == 0o600
        data.chmod(0o700)
        assert database_path(data).exists()
    finally:
        data.chmod(0o700)


def test_a_noenter_sandbox_can_still_be_destroyed(tmp_path: Path, real_tq: Path) -> None:
    root, data = prepared("@noenter\n@db new\n$ tq list\n", tmp_path, real_tq)
    assert stat.S_IMODE(data.stat().st_mode) == 0o600
    destroy(root)
    assert not root.exists()


def test_a_noenter_scenario_runs_and_leaves_nothing_unremovable(tq: Path, tmp_path: Path) -> None:
    result = run_one("@noenter\n$ tq echo hi\nhi\n", tq, tmp_path)
    assert result.status == "PASS", result.message
    assert stat.S_IMODE((tmp_path / "work").stat().st_mode) & 0o700 == 0o700
    assert not any((tmp_path / "work").iterdir())


def test_a_noenter_scenario_with_a_new_database_is_destroyed(real_tq: Path, tmp_path: Path) -> None:
    text = (
        "@noenter\n@db new\n$ tq list\n"
        "! tq: Cannot open the data location <ANY>: permission denied. "
        "Check that you may open that folder and read and write the files in it.\n"
        "[exit 1]\n"
    )
    result = run_one(text, real_tq, tmp_path)
    assert result.status == "PASS", result.message
    assert not any((tmp_path / "work").iterdir())


# --- @data-link-to-mnt (nothing is ever created under /mnt) -----------------------------------


def test_data_link_to_mnt_makes_the_data_home_a_link_to_a_missing_mnt_path(
    tmp_path: Path, tq: Path
) -> None:
    root, data = prepared("@data-link-to-mnt\n$ tq list\n", tmp_path, tq)
    assert data == root / "data-link"
    assert data.is_symlink()
    target = Path(str(data.readlink()))
    assert target == Path("/mnt") / f"tq-qa-{root.name}"
    assert not target.exists()
    assert not target.is_symlink()


def test_created_under_mnt_names_the_link_target_when_it_exists(tmp_path: Path) -> None:
    target = tmp_path / "target"
    target.mkdir()
    data = tmp_path / "data-link"
    data.symlink_to(target)
    found = created_under_mnt(scenario("@data-link-to-mnt\n$ tq list\n"), data)
    assert found == f"tq created {target}, which is under /mnt"


def test_created_under_mnt_says_nothing_when_the_link_target_is_missing(tmp_path: Path) -> None:
    data = tmp_path / "data-link"
    data.symlink_to(tmp_path / "missing")
    assert created_under_mnt(scenario("@data-link-to-mnt\n$ tq list\n"), data) is None


# --- @fake-powershell -------------------------------------------------------------------------


def test_a_fake_powershell_is_first_on_the_path_and_exits_zero(tq: Path, tmp_path: Path) -> None:
    text = "@fake-powershell\n$ tq powershell\npowershell.exe\nTrue\n0\n''\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_failing_fake_powershell_exits_one_and_says_so(tq: Path, tmp_path: Path) -> None:
    text = (
        "@fake-powershell fail\n$ tq powershell\npowershell.exe\nTrue\n1\n"
        "'fake powershell failed'\n"
    )
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


# --- <DIGITS:n> in expected lines and expand_digits (design D6) -------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [("<DIGITS:1>", "1"), ("#<DIGITS:4>", "#1000"), ("<DIGITS:2> and <DIGITS:3>", "10 and 100")],
)
def test_expand_digits_gives_one_and_zeros(text: str, expected: str) -> None:
    assert expand_digits(text) == expected


def test_expand_digits_refuses_zero_digits() -> None:
    with pytest.raises(
        ScenarioError, match=re.escape("digits <DIGITS:0> needs at least one digit")
    ):
        expand_digits("<DIGITS:0>")


def test_an_expected_line_matches_the_digits_literally() -> None:
    assert match_lines(["#<DIGITS:4>"], ["#1000"]) is None
    assert match_lines(["#<DIGITS:4>"], ["#1001"]) is not None
    assert match_lines(["added #<DIGITS:2>  x"], ["added #10  x"]) is None


def test_the_digits_in_an_expected_line_combine_with_the_other_placeholders() -> None:
    assert match_lines(["<DIGITS:3> <ANY>"], ["100 whatever"]) is None
