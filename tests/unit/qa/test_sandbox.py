"""Tests of the sandbox's starting states, environment, lock and kept write-ahead log."""

import re
import shutil
import sqlite3
import time
from pathlib import Path

import pytest

from qa_lib.locations import SandboxError, database_path
from qa_lib.model import Scenario
from qa_lib.old_database import build_version_2_database
from qa_lib.process import exit_status, held_write_lock, kept_write_ahead_log
from qa_lib.sandbox import (
    NEWER_SCHEMA_VERSION,
    build_env,
    created_under_mnt,
    data_home,
    prepare,
)
from qa_lib.transcript import parse_scenarios
from tq.storage.schema import SCHEMA_VERSION


def scenario(text: str) -> Scenario:
    (parsed,) = parse_scenarios("## QA-001 T [x]\n" + text, "t.md")
    return parsed


def make_database(tmp_path: Path) -> Path:
    """A real write-ahead-log database with two tasks, at the path the runner uses."""
    db = database_path(tmp_path / "data")
    build_version_2_database(db)
    return db


def read_titles(db: Path) -> list[str]:
    connection = sqlite3.connect(db)
    try:
        rows = connection.execute("SELECT title FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()
    return [row[0] for row in rows]


# --- paths --------------------------------------------------------------------------------------


def test_the_database_is_tq_tq_db_under_the_data_home(tmp_path: Path) -> None:
    assert database_path(tmp_path / "d") == tmp_path / "d" / "tq" / "tq.db"


def test_the_data_home_is_data_under_the_sandbox_root(tmp_path: Path) -> None:
    assert data_home(tmp_path / "abc", scenario("$ tq list\n")) == tmp_path / "abc" / "data"


def test_the_data_home_of_a_data_under_mnt_scenario_is_a_new_name_directly_under_mnt(
    tmp_path: Path,
) -> None:
    home = data_home(tmp_path / "abc123", scenario("@data-under-mnt\n$ tq list\n"))
    assert home == Path("/mnt/tq-qa-abc123")


# --- the environment of one command --------------------------------------------------------------


def test_build_env_gives_private_paths_and_utc(tmp_path: Path) -> None:
    root = tmp_path / "root"
    data = root / "data"
    env = build_env(root, data, {})
    assert env["XDG_DATA_HOME"] == str(data)
    assert env["HOME"] == str(root / "home")
    assert env["TZ"] == "UTC"
    assert env["PATH"] == "/usr/bin:/bin"


def test_build_env_applies_the_settings_it_is_given(tmp_path: Path) -> None:
    env = build_env(tmp_path, tmp_path / "data", {"TZ": "Asia/Tokyo", "LANG": "C"})
    assert (env["TZ"], env["LANG"]) == ("Asia/Tokyo", "C")


def test_build_env_follows_the_settings_of_each_call_so_the_zone_can_change(
    tmp_path: Path,
) -> None:
    data = tmp_path / "data"
    first = build_env(tmp_path, data, {})
    second = build_env(tmp_path, data, {"TZ": "Asia/Tokyo"})
    third = build_env(tmp_path, data, {"TZ": "Europe/Berlin"})
    assert [first["TZ"], second["TZ"], third["TZ"]] == ["UTC", "Asia/Tokyo", "Europe/Berlin"]


def test_build_env_uses_the_data_it_is_given_not_a_fixed_folder(tmp_path: Path) -> None:
    elsewhere = tmp_path / "elsewhere"
    assert build_env(tmp_path, elsewhere, {})["XDG_DATA_HOME"] == str(elsewhere)


@pytest.mark.parametrize(
    "key",
    [
        "PATH",
        "HOME",
        "XDG_DATA_HOME",
        "XDG_CONFIG_HOME",
        "XDG_CACHE_HOME",
        "UV_TOOL_DIR",
        "PYTHONPATH",
    ],
)
def test_build_env_refuses_a_variable_that_isolates_the_sandbox(tmp_path: Path, key: str) -> None:
    with pytest.raises(SandboxError, match="may not set"):
        build_env(tmp_path, tmp_path / "data", {key: "/x"})


# --- starting states -----------------------------------------------------------------------------


def test_the_newer_schema_version_is_far_above_any_real_one() -> None:
    assert NEWER_SCHEMA_VERSION > 10 * SCHEMA_VERSION


def test_an_empty_database_is_a_file_of_zero_bytes(tmp_path: Path) -> None:
    data = tmp_path / "data"
    prepare(scenario("@db empty\n$ tq list\n"), data, tmp_path / "unused", {})
    db = database_path(data)
    assert db.is_file()
    assert db.stat().st_size == 0


def test_a_newer_database_has_no_tables_and_a_far_future_version(tmp_path: Path) -> None:
    data = tmp_path / "data"
    prepare(scenario("@db newer\n$ tq list\n"), data, tmp_path / "unused", {})
    connection = sqlite3.connect(database_path(data))
    try:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == NEWER_SCHEMA_VERSION
        assert connection.execute("SELECT count(*) FROM sqlite_master").fetchone()[0] == 0
    finally:
        connection.close()


def test_a_database_that_is_a_directory(tmp_path: Path) -> None:
    data = tmp_path / "data"
    prepare(scenario("@db directory\n$ tq list\n"), data, tmp_path / "unused", {})
    assert database_path(data).is_dir()


def test_a_data_under_mnt_scenario_creates_nothing_at_all(tmp_path: Path) -> None:
    data = tmp_path / "not-made" / "data"
    prepare(scenario("@data-under-mnt\n$ tq list\n"), data, tmp_path / "unused", {})
    assert not data.exists()
    assert not data.parent.exists()


# --- the check after the commands -----------------------------------------------------------


def test_created_under_mnt_names_the_folder_when_it_exists(tmp_path: Path) -> None:
    data = tmp_path / "made"
    data.mkdir()
    assert (
        created_under_mnt(scenario("@data-under-mnt\n$ tq list\n"), data)
        == f"tq created {data}, which is under /mnt"
    )


def test_created_under_mnt_is_none_when_nothing_was_made(tmp_path: Path) -> None:
    assert created_under_mnt(scenario("@data-under-mnt\n$ tq list\n"), tmp_path / "no") is None


def test_created_under_mnt_ignores_a_scenario_without_the_directive(tmp_path: Path) -> None:
    assert created_under_mnt(scenario("$ tq list\n"), tmp_path) is None


def test_created_under_mnt_deletes_nothing(tmp_path: Path) -> None:
    data = tmp_path / "made"
    data.mkdir()
    (data / "file").write_text("x")
    created_under_mnt(scenario("@data-under-mnt\n$ tq list\n"), data)
    assert (data / "file").read_text() == "x"


# --- exit status ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("returncode", "status"),
    [(0, 0), (1, 1), (3, 3), (141, 141), (-1, 129), (-2, 130), (-9, 137), (-15, 143)],
)
def test_exit_status_is_128_plus_the_signal_number_for_a_signal(
    returncode: int, status: int
) -> None:
    assert exit_status(returncode) == status


# --- the held write lock --------------------------------------------------------------------


def test_a_held_lock_blocks_a_writer_until_it_is_released(tmp_path: Path) -> None:
    db = make_database(tmp_path)
    with held_write_lock(db, 0.2):
        writer = sqlite3.connect(db, timeout=0, isolation_level=None)
        try:
            with pytest.raises(sqlite3.OperationalError, match="locked"):
                writer.execute("BEGIN IMMEDIATE")
        finally:
            writer.close()
    writer = sqlite3.connect(db, timeout=0, isolation_level=None)
    try:
        writer.execute("BEGIN IMMEDIATE")  # the lock is gone
        writer.execute("ROLLBACK")
    finally:
        writer.close()


def test_a_writer_that_waits_gets_in_after_the_lock_time_while_the_block_still_runs(
    tmp_path: Path,
) -> None:
    """F-01: the lock is released on time, not when the block ends."""
    db = make_database(tmp_path)
    with held_write_lock(db, 0.3):
        writer = sqlite3.connect(db, timeout=5, isolation_level=None)
        start = time.monotonic()
        try:
            writer.execute("BEGIN IMMEDIATE")
            waited = time.monotonic() - start
            writer.execute("ROLLBACK")
        finally:
            writer.close()
    assert 0.1 <= waited < 3


def test_a_held_lock_still_lets_a_reader_read(tmp_path: Path) -> None:
    db = make_database(tmp_path)
    with held_write_lock(db, 0.1):
        assert len(read_titles(db)) == 2


def test_leaving_the_lock_waits_for_the_rest_of_its_time(tmp_path: Path) -> None:
    db = make_database(tmp_path)
    start = time.monotonic()
    with held_write_lock(db, 0.2):
        pass  # the block is instant; leaving must still wait
    assert time.monotonic() - start >= 0.2


def test_the_lock_changes_nothing_in_the_database(tmp_path: Path) -> None:
    db = make_database(tmp_path)
    with held_write_lock(db, 0.1):
        pass
    assert read_titles(db) == ["earlier task one", "earlier task two"]


def test_a_lock_on_a_missing_database_is_refused_and_creates_nothing(tmp_path: Path) -> None:
    db = database_path(tmp_path / "data")
    with pytest.raises(SandboxError), held_write_lock(db, 0.1):
        pytest.fail("the block must not run")
    assert not db.exists()
    assert not tmp_path.joinpath("data").exists()


def make_unopenable(tmp_path: Path, kind: str) -> Path:
    """A task database path holding a text file or a directory."""
    db = database_path(tmp_path / "data")
    db.parent.mkdir(parents=True)
    if kind == "text":
        db.write_text("this is not a database\n")
    else:
        db.mkdir()
    return db


@pytest.mark.parametrize("kind", ["text", "directory"])
def test_a_lock_on_a_file_sqlite_cannot_open_is_refused_at_once(tmp_path: Path, kind: str) -> None:
    db = make_unopenable(tmp_path, kind)
    start = time.monotonic()
    with (
        pytest.raises(SandboxError, match=rf"^cannot hold a write lock on {re.escape(str(db))}: "),
        held_write_lock(db, 3),
    ):
        pytest.fail("the block must not run")
    assert time.monotonic() - start < 1.5  # nothing is slept when the lock was never taken


@pytest.mark.parametrize("kind", ["text", "directory"])
def test_a_kept_log_on_a_file_sqlite_cannot_open_is_refused(tmp_path: Path, kind: str) -> None:
    db = make_unopenable(tmp_path, kind)
    with (
        pytest.raises(
            SandboxError, match=rf"^cannot keep the write-ahead log of {re.escape(str(db))}: "
        ),
        kept_write_ahead_log(db),
    ):
        pytest.fail("the block must not run")


def test_a_kept_log_on_a_database_not_in_wal_mode_is_refused(tmp_path: Path) -> None:
    db = database_path(tmp_path / "data")
    db.parent.mkdir(parents=True)
    db.write_bytes(b"")  # an empty file: SQLite would open it in the rollback-journal mode
    with (
        pytest.raises(
            SandboxError, match=rf"^{re.escape(str(db))} is not in write-ahead-log mode$"
        ),
        kept_write_ahead_log(db),
    ):
        pytest.fail("the block must not run")


# --- the kept write-ahead log ---------------------------------------------------------------


def write_task(db: Path, title: str) -> None:
    connection = sqlite3.connect(db, isolation_level=None)
    try:
        connection.execute("INSERT INTO tasks (title, created_utc) VALUES (?, 1)", (title,))
    finally:
        connection.close()


def test_a_write_made_inside_the_block_stays_in_the_log(tmp_path: Path) -> None:
    db = make_database(tmp_path)
    wal = Path(f"{db}-wal")
    with kept_write_ahead_log(db):
        write_task(db, "kept")
    assert wal.is_file()
    assert wal.stat().st_size > 0
    alone = tmp_path / "alone" / "tq.db"
    alone.parent.mkdir()
    shutil.copyfile(db, alone)  # the file without its log
    assert read_titles(alone) == ["earlier task one", "earlier task two"]


def test_a_later_open_still_sees_the_row_that_is_in_the_log(tmp_path: Path) -> None:
    db = make_database(tmp_path)
    with kept_write_ahead_log(db):
        write_task(db, "kept")
    assert read_titles(db) == ["earlier task one", "earlier task two", "kept"]


def test_a_kept_log_without_a_write_loses_nothing(tmp_path: Path) -> None:
    db = make_database(tmp_path)
    with kept_write_ahead_log(db):
        pass
    assert read_titles(db) == ["earlier task one", "earlier task two"]


def test_a_kept_log_on_a_missing_database_is_refused_and_creates_nothing(tmp_path: Path) -> None:
    db = database_path(tmp_path / "data")
    with pytest.raises(SandboxError), kept_write_ahead_log(db):
        pytest.fail("the block must not run")
    assert not db.exists()
    assert not tmp_path.joinpath("data").exists()
