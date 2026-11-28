"""Tests of running @lock, @keep-wal, @signal, @env changes and @data-under-mnt."""

import shutil
import sqlite3
import stat
import sys
import time
from pathlib import Path

import pytest

from qa_lib.explore import explore
from qa_lib.locations import SandboxError, database_path
from qa_lib.model import Command, Scenario
from qa_lib.old_database import build_version_2_database
from qa_lib.process import run_command
from qa_lib.runner import Result, run_scenarios
from qa_lib.sandbox import build_env
from qa_lib.transcript import parse_scenarios

FAKE_TQ = """\
#!{python}
import os, sqlite3, sys, time
from pathlib import Path

args = sys.argv[1:]
data = Path(os.environ["XDG_DATA_HOME"])
db = data / "tq" / "tq.db"
if args[:1] == ["echo"]:
    print(" ".join(args[1:]))
elif args[:1] == ["tz"]:
    print(os.environ.get("TZ"))
elif args[:1] == ["stamp"]:
    print(time.time())
elif args[:1] == ["sleepy"]:
    time.sleep(30)
elif args[:1] == ["trywrite"]:
    connection = sqlite3.connect(db, timeout=0, isolation_level=None)
    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("ROLLBACK")
        print("wrote")
    except sqlite3.OperationalError:
        print("locked")
    finally:
        connection.close()
elif args[:1] == ["waitwrite"]:
    connection = sqlite3.connect(db, timeout=5, isolation_level=None)
    connection.execute("BEGIN IMMEDIATE")
    connection.execute("ROLLBACK")
    connection.close()
    print("wrote")
elif args[:1] == ["addrow"]:
    connection = sqlite3.connect(db, isolation_level=None)
    connection.execute("INSERT INTO tasks (title, created_utc) VALUES ('kept', 1)")
    connection.close()
elif args[:1] == ["walsize"]:
    wal = Path(str(db) + "-wal")
    print(wal.exists() and wal.stat().st_size > 0)
elif args[:1] == ["count"]:
    connection = sqlite3.connect(db)
    print(connection.execute("SELECT count(*) FROM tasks WHERE title = 'kept'").fetchone()[0])
    connection.close()
elif args[:1] == ["mkdata"]:
    data.mkdir(parents=True)
"""


@pytest.fixture
def tq(tmp_path: Path) -> Path:
    path = tmp_path / "fake-tq"
    path.write_text(FAKE_TQ.format(python=sys.executable))
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


def scenario(text: str) -> Scenario:
    (parsed,) = parse_scenarios("## QA-001 T [x]\n" + text, "t.md")
    return parsed


def run_one(text: str, tq: Path, tmp_path: Path, timeout: float = 20) -> Result:
    (result,) = run_scenarios([scenario(text)], tq, tmp_path / "work", timeout)
    return result


def sandbox(tmp_path: Path) -> tuple[Path, Path, dict[str, str]]:
    """A root, a data home inside it and the environment for a command there."""
    root = tmp_path / "root"
    data = root / "data"
    data.mkdir(parents=True)
    return root, data, build_env(root, data, {})


NO_DATABASE = "there is none yet; start with @db or a command that creates one"


# --- the environment of each command -------------------------------------------------------------


def test_the_zone_can_change_partway_through_a_scenario(tq: Path, tmp_path: Path) -> None:
    text = (
        "$ tq tz\nUTC\n@env TZ=Asia/Tokyo\n$ tq tz\nAsia/Tokyo\n"
        "@env TZ=Europe/Berlin\n$ tq tz\nEurope/Berlin\n"
    )
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_zone_set_before_the_first_command_holds_until_it_is_replaced(
    tq: Path, tmp_path: Path
) -> None:
    text = "@env TZ=Asia/Tokyo\n$ tq tz\nAsia/Tokyo\n@env TZ=UTC\n$ tq tz\nUTC\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_parallel_commands_get_their_own_environment(tq: Path, tmp_path: Path) -> None:
    text = "$ tq tz\nUTC\n@env TZ=Asia/Tokyo\n@parallel 2\n$ tq tz\n$ tq tz\n$ tq tz\nAsia/Tokyo\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message
    assert result.outputs[1:3] == [["Asia/Tokyo"], ["Asia/Tokyo"]]


def test_a_variable_that_isolates_the_sandbox_is_refused_after_a_command_too(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("$ tq echo x\nx\n@env PATH=/x\n$ tq echo x\nx\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "may not set PATH" in result.message


# --- @lock ----------------------------------------------------------------------------------------


def test_a_command_run_under_a_lock_cannot_write(tq: Path, tmp_path: Path) -> None:
    text = "@db v2\n@lock 0.5\n$ tq trywrite\nlocked\n$ tq trywrite\nwrote\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_command_that_waits_for_a_short_lock_gets_in_when_the_lock_time_is_over(
    tq: Path, tmp_path: Path
) -> None:
    """F-01: the lock lasts N seconds, not as long as the locked command."""
    start = time.monotonic()
    result = run_one("@db v2\n@lock 0.5\n$ tq waitwrite\nwrote\n", tq, tmp_path)
    assert result.status == "PASS", result.message
    assert time.monotonic() - start < 3


def test_the_command_after_a_lock_starts_only_after_the_lock_time(tq: Path, tmp_path: Path) -> None:
    result = run_one("@db v2\n@lock 1\n$ tq stamp\n<ANY>\n$ tq stamp\n<ANY>\n", tq, tmp_path)
    assert result.status == "PASS", result.message
    first, second = (float(lines[0]) for lines in result.outputs)
    assert second - first >= 0.5  # the first command itself runs for well under a second


def test_a_lock_without_a_database_fails_the_scenario_with_the_line(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("@lock 1\n$ tq echo x\nx\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert f"line 3: @lock needs a task database, and {NO_DATABASE}" in result.message


# --- @keep-wal ------------------------------------------------------------------------------


def test_a_written_row_is_left_in_the_log_and_a_later_open_sees_it(
    tq: Path, tmp_path: Path
) -> None:
    text = "@db v2\n@keep-wal\n$ tq addrow\n$ tq walsize\nTrue\n$ tq count\n1\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_command_without_keep_wal_leaves_no_log(tq: Path, tmp_path: Path) -> None:
    result = run_one("@db v2\n$ tq addrow\n$ tq walsize\nFalse\n", tq, tmp_path)
    assert result.status == "PASS", result.message


def test_keep_wal_without_a_database_fails_the_scenario_with_the_line(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("$ tq echo x\nx\n@keep-wal\n$ tq echo x\nx\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert f"line 5: @keep-wal needs a task database, and {NO_DATABASE}" in result.message


# --- @signal --------------------------------------------------------------------------------


@pytest.mark.parametrize(("name", "status"), [("TERM", 143), ("HUP", 129), ("KILL", 137)])
def test_a_signal_ends_a_sleeping_command_with_128_plus_its_number(
    tq: Path, tmp_path: Path, name: str, status: int
) -> None:
    text = f"@signal {name} 0.3\n$ tq sleepy\n[exit {status}]\n$ tq echo after\nafter\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_signalled_command_fails_when_exit_zero_is_expected(tq: Path, tmp_path: Path) -> None:
    result = run_one("@signal TERM 0.3\n$ tq sleepy\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "exit status 143, expected 0" in result.message


def test_run_command_sends_the_signal_after_its_delay(tq: Path, tmp_path: Path) -> None:
    root, data, env = sandbox(tmp_path)
    command = Command(text="tq sleepy", line=3, signal="TERM", signal_after=0.6)
    start = time.monotonic()
    code, out, err = run_command(command, tq, env, root, data, 20)
    elapsed = time.monotonic() - start
    assert (code, out, err) == (143, [], [])
    assert 0.6 <= elapsed < 15


def test_run_command_sends_no_signal_to_a_command_that_has_finished(
    tq: Path, tmp_path: Path
) -> None:
    root, data, env = sandbox(tmp_path)
    command = Command(text="tq echo done", line=3, signal="TERM", signal_after=5)
    start = time.monotonic()
    result = run_command(command, tq, env, root, data, 20)
    assert result == (0, ["done"], [])
    assert time.monotonic() - start < 4


def test_run_command_without_directives_works_as_before(tq: Path, tmp_path: Path) -> None:
    root, data, env = sandbox(tmp_path)
    command = Command(text="tq echo hello world", line=3)
    assert run_command(command, tq, env, root, data, 20) == (0, ["hello world"], [])


def test_run_command_keeps_a_non_waiting_writer_out_and_returns_after_the_lock_time(
    tq: Path, tmp_path: Path
) -> None:
    root, data, env = sandbox(tmp_path)
    build_version_2_database(database_path(data))
    command = Command(text="tq trywrite", line=3, lock_seconds=0.8)
    start = time.monotonic()
    result = run_command(command, tq, env, root, data, 20)
    assert result == (0, ["locked"], [])
    assert time.monotonic() - start >= 0.8


def test_run_command_names_its_line_when_the_lock_has_no_database(tq: Path, tmp_path: Path) -> None:
    root, data, env = sandbox(tmp_path)
    command = Command(text="tq echo x", line=7, lock_seconds=1)
    with pytest.raises(
        SandboxError, match=rf"^line 7: @lock needs a task database, and {NO_DATABASE}$"
    ):
        run_command(command, tq, env, root, data, 20)
    assert not database_path(data).exists()


def test_run_command_names_its_line_when_the_kept_log_has_no_database(
    tq: Path, tmp_path: Path
) -> None:
    root, data, env = sandbox(tmp_path)
    command = Command(text="tq echo x", line=9, keep_wal=True)
    with pytest.raises(
        SandboxError, match=rf"^line 9: @keep-wal needs a task database, and {NO_DATABASE}$"
    ):
        run_command(command, tq, env, root, data, 20)
    assert not database_path(data).exists()


def test_a_lock_on_a_file_that_is_not_a_database_fails_the_scenario_with_the_line(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("@db corrupt\n@lock 1\n$ tq echo x\nx\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "line 4: @lock: cannot hold a write lock on" in result.message
    assert "Traceback" not in result.message


def test_keep_wal_on_a_file_that_is_not_a_database_fails_the_scenario_with_the_line(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("@db corrupt\n@keep-wal\n$ tq echo x\nx\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "line 4: @keep-wal: cannot keep the write-ahead log of" in result.message
    assert "Traceback" not in result.message


def test_keep_wal_on_a_database_not_in_wal_mode_fails_the_scenario_with_the_line(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("@db empty\n@keep-wal\n$ tq echo x\nx\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "line 4: @keep-wal: " in result.message
    assert "is not in write-ahead-log mode" in result.message


def test_run_command_names_its_line_when_sqlite_refuses_the_lock(tq: Path, tmp_path: Path) -> None:
    root, data, env = sandbox(tmp_path)
    db = database_path(data)
    db.parent.mkdir(parents=True)
    db.write_text("this is not a database\n")
    command = Command(text="tq echo x", line=7, lock_seconds=1)
    with pytest.raises(SandboxError, match=r"^line 7: @lock: cannot hold a write lock on "):
        run_command(command, tq, env, root, data, 20)


def test_run_command_names_its_line_when_sqlite_refuses_the_kept_log(
    tq: Path, tmp_path: Path
) -> None:
    root, data, env = sandbox(tmp_path)
    db = database_path(data)
    db.parent.mkdir(parents=True)
    db.write_text("this is not a database\n")
    command = Command(text="tq echo x", line=8, keep_wal=True)
    with pytest.raises(
        SandboxError, match=r"^line 8: @keep-wal: cannot keep the write-ahead log of "
    ):
        run_command(command, tq, env, root, data, 20)


def test_run_command_leaves_the_row_in_the_log_for_keep_wal(tq: Path, tmp_path: Path) -> None:
    root, data, env = sandbox(tmp_path)
    db = database_path(data)
    build_version_2_database(db)
    command = Command(text="tq addrow", line=3, keep_wal=True)
    assert run_command(command, tq, env, root, data, 20) == (0, [], [])
    wal = Path(f"{db}-wal")
    assert wal.is_file()
    assert wal.stat().st_size > 0
    alone = tmp_path / "alone.db"
    shutil.copyfile(db, alone)
    connection = sqlite3.connect(alone)
    try:
        count = connection.execute("SELECT count(*) FROM tasks WHERE title = 'kept'").fetchone()[0]
    finally:
        connection.close()
    assert count == 0


# --- @data-under-mnt (the data home is a path the test controls) ----------------------------


@pytest.fixture
def fake_mnt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Stand in for the /mnt path with a folder under tmp_path; nothing is made under /mnt."""
    place = tmp_path / "fake-mnt" / "tq-qa-x"

    def home(root: Path, scenario: Scenario) -> Path:
        return place

    monkeypatch.setattr("qa_lib.runner.data_home", home)
    monkeypatch.setattr("qa_lib.explore.data_home", home)
    return place


def test_a_data_under_mnt_scenario_passes_when_the_command_creates_nothing(
    tq: Path, tmp_path: Path, fake_mnt: Path
) -> None:
    result = run_one("@data-under-mnt\n$ tq echo hi\nhi\n", tq, tmp_path)
    assert result.status == "PASS", result.message
    assert not fake_mnt.exists()


def test_a_data_under_mnt_scenario_fails_when_the_command_creates_the_folder(
    tq: Path, tmp_path: Path, fake_mnt: Path
) -> None:
    result = run_one("@data-under-mnt\n$ tq mkdata\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert f"tq created {fake_mnt}, which is under /mnt" in result.message


def test_a_wrong_output_is_reported_before_the_mnt_check(
    tq: Path, tmp_path: Path, fake_mnt: Path
) -> None:
    result = run_one("@data-under-mnt\n$ tq mkdata\nsomething\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "stdout" in result.message
    assert "which is under /mnt" not in result.message


# --- exploration ----------------------------------------------------------------------------


def test_explore_changes_the_zone_partway_through(tq: Path, tmp_path: Path) -> None:
    lines = explore(scenario("$ tq tz\n@env TZ=Asia/Tokyo\n$ tq tz\n"), tq, tmp_path / "w", 20)
    assert lines == [
        "## QA-001 T",
        "$ tq tz",
        "UTC",
        "[exit 0]",
        "$ tq tz",
        "Asia/Tokyo",
        "[exit 0]",
    ]


def test_explore_shows_the_exit_status_of_a_signalled_command(tq: Path, tmp_path: Path) -> None:
    lines = explore(scenario("@signal TERM 0.3\n$ tq sleepy\n"), tq, tmp_path / "w", 20)
    assert lines == ["## QA-001 T", "$ tq sleepy", "[exit 143]"]


def test_explore_runs_a_lock(tq: Path, tmp_path: Path) -> None:
    lines = explore(scenario("@db v2\n@lock 0.5\n$ tq trywrite\n"), tq, tmp_path / "w", 20)
    assert lines == ["## QA-001 T", "$ tq trywrite", "locked", "[exit 0]"]


def test_explore_reports_a_lock_without_a_database_after_the_command(
    tq: Path, tmp_path: Path
) -> None:
    lines = explore(scenario("@lock 1\n$ tq echo x\n"), tq, tmp_path / "w", 20)
    assert lines == [
        "## QA-001 T",
        "$ tq echo x",
        f"[line 3: @lock needs a task database, and {NO_DATABASE}]",
    ]


def test_explore_reports_a_kept_log_without_a_database_after_the_command(
    tq: Path, tmp_path: Path
) -> None:
    lines = explore(scenario("@keep-wal\n$ tq echo x\n"), tq, tmp_path / "w", 20)
    assert lines == [
        "## QA-001 T",
        "$ tq echo x",
        f"[line 3: @keep-wal needs a task database, and {NO_DATABASE}]",
    ]


def test_explore_shows_a_refused_variable_after_its_command_and_keeps_earlier_output(
    tq: Path, tmp_path: Path
) -> None:
    lines = explore(scenario("$ tq echo x\n@env PATH=/x\n$ tq echo y\n"), tq, tmp_path / "w", 20)
    assert lines == [
        "## QA-001 T",
        "$ tq echo x",
        "x",
        "[exit 0]",
        "$ tq echo y",
        "[a scenario may not set PATH]",
    ]


def test_explore_ends_with_a_line_when_the_command_created_the_mnt_folder(
    tq: Path, tmp_path: Path, fake_mnt: Path
) -> None:
    lines = explore(scenario("@data-under-mnt\n$ tq mkdata\n"), tq, tmp_path / "w", 20)
    assert lines == [
        "## QA-001 T",
        "$ tq mkdata",
        "[exit 0]",
        f"[tq created {fake_mnt}, which is under /mnt]",
    ]


def test_explore_adds_no_mnt_line_when_nothing_was_created(
    tq: Path, tmp_path: Path, fake_mnt: Path
) -> None:
    lines = explore(scenario("@data-under-mnt\n$ tq echo hi\n"), tq, tmp_path / "w", 20)
    assert lines == ["## QA-001 T", "$ tq echo hi", "hi", "[exit 0]"]
