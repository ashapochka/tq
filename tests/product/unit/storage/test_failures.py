"""Tests of how storage turns database and file-system failures into user errors.

Each failure is produced for real, against SQLite in a temporary folder: a
read-only folder or file, a text file in place of the database, and a write
lock held by a second connection. Only the busy timeout is shortened.
"""

import os
import sqlite3
import stat
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from support.configuration import configured_settings
from support.sqlite_errors import coded
from tq.domain.errors import TqError
from tq.domain.settings import Settings
from tq.storage import failures
from tq.storage.environment import Environment
from tq.storage.paths import data_directory
from tq.storage.task_store import TaskStore

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()
QUICK = replace(SETTINGS, busy_timeout_seconds=0.1)
needs_permissions = pytest.mark.skipif(
    os.geteuid() == 0, reason="root ignores file permissions, so the failure cannot be produced"
)


@pytest.fixture
def db_path(tmp_path: Path) -> Iterator[Path]:
    """A task database with one task, whose folder permissions are restored afterwards."""
    folder = tmp_path / SETTINGS.data_directory
    folder.mkdir()
    path = folder / SETTINGS.database_file
    store = TaskStore(path, SETTINGS)
    store.add("existing", None, NOW)
    store.close()
    yield path
    folder.chmod(stat.S_IRWXU)
    path.chmod(stat.S_IRUSR | stat.S_IWUSR)


def open_and_list(path: Path, settings: Settings = SETTINGS) -> None:
    store = TaskStore(path, settings)
    try:
        store.all_tasks()
    finally:
        store.close()


@needs_permissions
def test_a_read_only_folder_is_data_not_writable(db_path: Path) -> None:
    db_path.parent.chmod(stat.S_IRUSR | stat.S_IXUSR)
    with pytest.raises(failures.DataNotWritableError) as raised:
        open_and_list(db_path)
    assert str(db_path.parent) in str(raised.value)
    assert isinstance(raised.value.__cause__, sqlite3.Error)
    assert isinstance(raised.value, TqError)


@needs_permissions
def test_a_read_only_file_is_data_not_writable(db_path: Path) -> None:
    db_path.chmod(stat.S_IRUSR)
    store = TaskStore(db_path, SETTINGS)
    try:
        with pytest.raises(failures.DataNotWritableError):
            store.add("new", None, NOW)
    finally:
        store.close()


def test_a_text_file_is_not_a_database(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    path.write_bytes(b"notes\n")
    with pytest.raises(failures.NotADatabaseError) as raised:
        open_and_list(path)
    assert str(path) in str(raised.value)
    assert path.read_bytes() == b"notes\n"
    assert f"not a {SETTINGS.command} task database" in str(raised.value)


def test_the_not_a_database_message_names_the_command_it_is_given(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    path.write_bytes(b"notes\n")
    with pytest.raises(failures.NotADatabaseError) as raised:
        open_and_list(path, replace(SETTINGS, command="tqx"))
    assert "not a tqx task database" in str(raised.value)
    assert failures.NotADatabaseError(path, "tqx").args == raised.value.args


def test_a_lock_held_past_the_timeout_is_busy(db_path: Path) -> None:
    store = TaskStore(db_path, QUICK)  # opening also writes (the schema check), so open first
    holder = sqlite3.connect(db_path, isolation_level=None)
    holder.execute("BEGIN IMMEDIATE")
    try:
        with pytest.raises(failures.DatabaseBusyError) as raised:
            store.add("new", None, NOW)
        assert str(db_path) in str(raised.value)
        assert "0.1 seconds" in str(raised.value)
        assert "try again" in str(raised.value).lower()
    finally:
        store.close()
        holder.execute("ROLLBACK")
        holder.close()


def test_a_lock_held_past_the_timeout_is_busy_for_a_state_change(db_path: Path) -> None:
    store = TaskStore(db_path, QUICK)
    holder = sqlite3.connect(db_path, isolation_level=None)
    holder.execute("BEGIN IMMEDIATE")
    try:
        with pytest.raises(failures.DatabaseBusyError) as raised:
            store.changes.complete([1], NOW)
        assert str(db_path) in str(raised.value)
    finally:
        store.close()
        holder.execute("ROLLBACK")
        holder.close()


def test_another_database_error_is_reported_with_its_detail(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    with (
        pytest.raises(failures.DatabaseFailedError) as raised,
        failures.reported_as_tq_errors(path, SETTINGS),
    ):
        raise coded(sqlite3.OperationalError, "disk I/O error", sqlite3.SQLITE_IOERR)
    assert str(path) in str(raised.value)
    assert "disk I/O error" in str(raised.value)


def test_a_busy_database_is_reported_with_the_timeout_of_the_settings(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    with (
        pytest.raises(failures.DatabaseBusyError) as raised,
        failures.reported_as_tq_errors(path, replace(SETTINGS, busy_timeout_seconds=2.5)),
    ):
        raise coded(sqlite3.OperationalError, "database is locked", sqlite3.SQLITE_BUSY)
    assert "2.5 seconds" in str(raised.value)
    assert failures.DatabaseBusyError(path, 2.5).args == raised.value.args


def test_a_text_file_error_is_reported_with_the_command_of_the_settings(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    with (
        pytest.raises(failures.NotADatabaseError) as raised,
        failures.reported_as_tq_errors(path, replace(SETTINGS, command="tqx")),
    ):
        raise coded(sqlite3.DatabaseError, "file is not a database", sqlite3.SQLITE_NOTADB)
    assert "not a tqx task database" in str(raised.value)


def test_other_exceptions_pass_through_untouched(tmp_path: Path) -> None:
    with pytest.raises(KeyError), failures.reported_as_tq_errors(tmp_path / "tq.db", SETTINGS):
        raise KeyError("not a storage failure")


def test_a_working_store_is_unaffected(db_path: Path) -> None:
    store = TaskStore(db_path, SETTINGS)
    try:
        assert [task.title for task in store.all_tasks()] == ["existing"]
    finally:
        store.close()


@needs_permissions
def test_a_data_folder_that_cannot_be_created(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    parent = tmp_path / "share"
    parent.mkdir()
    parent.chmod(stat.S_IRUSR | stat.S_IXUSR)
    monkeypatch.setenv("XDG_DATA_HOME", str(parent))
    try:
        with pytest.raises(failures.DataFolderNotCreatedError) as raised:
            data_directory(Environment.of_this_process(), SETTINGS.data_directory)
    finally:
        parent.chmod(stat.S_IRWXU)
    assert str(parent / SETTINGS.data_directory) in str(raised.value)
    assert "XDG_DATA_HOME" in str(raised.value)
    assert isinstance(raised.value.__cause__, OSError)


@pytest.mark.parametrize(
    "error",
    [sqlite3.IntegrityError("CHECK constraint failed"), sqlite3.OperationalError("no such table")],
)
def test_a_database_error_storage_cannot_name_is_left_alone(
    tmp_path: Path, error: sqlite3.Error
) -> None:
    with pytest.raises(type(error)), failures.reported_as_tq_errors(tmp_path / "tq.db", SETTINGS):
        raise error


@pytest.mark.parametrize(
    ("kind", "detail", "code"),
    [
        (sqlite3.OperationalError, "disk I/O error", sqlite3.SQLITE_IOERR),
        (sqlite3.OperationalError, "unable to open database file", sqlite3.SQLITE_CANTOPEN),
        (sqlite3.OperationalError, "database or disk is full", sqlite3.SQLITE_FULL),
    ],
)
def test_named_input_output_failures_are_reported(
    tmp_path: Path, kind: type[sqlite3.Error], detail: str, code: int
) -> None:
    with (
        pytest.raises(failures.DatabaseFailedError, match=detail),
        failures.reported_as_tq_errors(tmp_path / "tq.db", SETTINGS),
    ):
        raise coded(kind, detail, code)


def reported_as(error: sqlite3.Error, tmp_path: Path) -> type[BaseException]:
    """Run the error through the reporting and return the type that comes out."""
    try:
        with failures.reported_as_tq_errors(tmp_path / "tq.db", SETTINGS):
            raise error
    except Exception as raised:
        return type(raised)
    raise AssertionError("nothing was raised")


@pytest.mark.parametrize(
    ("kind", "code", "expected"),
    [
        (sqlite3.OperationalError, sqlite3.SQLITE_READONLY, failures.DataNotWritableError),
        (
            sqlite3.OperationalError,
            sqlite3.SQLITE_READONLY_DIRECTORY,
            failures.DataNotWritableError,
        ),
        (sqlite3.DatabaseError, sqlite3.SQLITE_NOTADB, failures.NotADatabaseError),
        (sqlite3.OperationalError, sqlite3.SQLITE_BUSY, failures.DatabaseBusyError),
        (sqlite3.OperationalError, sqlite3.SQLITE_LOCKED, failures.DatabaseBusyError),
        (sqlite3.OperationalError, sqlite3.SQLITE_IOERR, failures.DatabaseFailedError),
        (sqlite3.OperationalError, sqlite3.SQLITE_FULL, failures.DatabaseFailedError),
        # SQLite raises a damaged file as a plain DatabaseError, not an OperationalError
        (sqlite3.DatabaseError, sqlite3.SQLITE_CORRUPT, failures.DatabaseDamagedError),
        (sqlite3.OperationalError, sqlite3.SQLITE_CANTOPEN, failures.DatabaseFailedError),
    ],
)
def test_a_condition_is_recognized_by_its_code_whatever_the_wording(
    tmp_path: Path, kind: type[sqlite3.Error], code: int, expected: type[BaseException]
) -> None:
    error = coded(kind, "something else", code)
    assert reported_as(error, tmp_path) is expected


@pytest.mark.parametrize(
    "error",
    [
        sqlite3.OperationalError("database is locked"),
        sqlite3.OperationalError("attempt to write a readonly database"),
        sqlite3.DatabaseError("file is not a database"),
        sqlite3.OperationalError("disk I/O error"),
        sqlite3.OperationalError("unable to open database file"),
    ],
)
def test_todays_wording_without_a_code_is_left_alone(tmp_path: Path, error: sqlite3.Error) -> None:
    assert reported_as(error, tmp_path) is type(error)


def test_a_real_full_database_is_a_failed_file(tmp_path: Path) -> None:
    path = tmp_path / "limited.db"
    connection = sqlite3.connect(path)
    try:
        connection.execute("CREATE TABLE one (x)")
        connection.execute("PRAGMA max_page_count = 1")
        with (
            pytest.raises(failures.DatabaseFailedError, match="database or disk is full"),
            failures.reported_as_tq_errors(path, SETTINGS),
        ):
            connection.execute("CREATE TABLE two (x)")
    finally:
        connection.close()


def test_cannot_open_on_a_folder_is_a_folder_in_place_of_the_database(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    path.mkdir()
    error = coded(sqlite3.OperationalError, "unable to open database file", sqlite3.SQLITE_CANTOPEN)
    with (
        pytest.raises(failures.DatabaseIsAFolderError) as raised,
        failures.reported_as_tq_errors(path, replace(SETTINGS, command="tqx")),
    ):
        raise error
    assert str(raised.value) == (
        f"{path} is a folder, not a tqx task database. "
        "It has not been changed; move it aside to start a new one."
    )
    assert isinstance(raised.value, TqError)


def test_the_damaged_message_is_exact(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    error = failures.DatabaseDamagedError(path, "database disk image is malformed")
    assert str(error) == (
        f"The task database {path} is damaged: database disk image is malformed. "
        "It has not been changed. SQLite's .recover command may save its tasks; "
        "otherwise restore it from a backup or move it aside to start a new one."
    )
    assert isinstance(error, TqError)


def test_the_data_location_not_created_message_is_exact(tmp_path: Path) -> None:
    error = failures.DataFolderNotCreatedError(tmp_path, "Permission denied")
    assert str(error) == (
        f"Cannot create the data location {tmp_path}: Permission denied. "
        "Create it yourself or set XDG_DATA_HOME to a folder you own."
    )


def test_the_data_folder_message_is_exact(tmp_path: Path) -> None:
    error = failures.DataFolderNotOpenedError(tmp_path)
    assert str(error) == (
        f"Cannot open the data location {tmp_path}: permission denied. "
        "Check that you may open that folder and read and write the files in it."
    )
    assert isinstance(error, TqError)


def test_a_real_damaged_page_is_a_damaged_database(tmp_path: Path) -> None:
    path = tmp_path / "damaged.db"
    connection = sqlite3.connect(path)
    try:
        connection.execute("CREATE TABLE notes (x)")
        connection.executemany("INSERT INTO notes VALUES (?)", [("a" * 500,)] * 200)
        connection.commit()
        page_size = connection.execute("PRAGMA page_size").fetchone()[0]
    finally:
        connection.close()
    with path.open("r+b") as file:  # page 3 is a leaf of the table: ruin its b-tree header
        file.seek(2 * page_size)
        file.write(b"\xff" * 100)
    connection = sqlite3.connect(path)
    try:
        with (
            pytest.raises(failures.DatabaseDamagedError, match="malformed") as raised,
            failures.reported_as_tq_errors(path, SETTINGS),
        ):
            connection.execute("SELECT sum(length(x)) FROM notes").fetchall()
        assert str(path) in str(raised.value)
    finally:
        connection.close()


def test_an_error_from_a_closed_connection_is_left_alone(tmp_path: Path) -> None:
    connection = sqlite3.connect(tmp_path / "closed.db")
    connection.close()
    with (
        pytest.raises(sqlite3.ProgrammingError),
        failures.reported_as_tq_errors(tmp_path / "closed.db", SETTINGS),
    ):
        connection.execute("SELECT 1")


@needs_permissions
def test_a_folder_without_write_permission_and_no_database_yet(tmp_path: Path) -> None:
    folder = tmp_path / SETTINGS.data_directory
    folder.mkdir()
    folder.chmod(stat.S_IRUSR | stat.S_IXUSR)
    try:
        with pytest.raises(failures.DataNotWritableError):
            TaskStore(folder / SETTINGS.database_file, SETTINGS)
    finally:
        folder.chmod(stat.S_IRWXU)


def test_a_data_location_that_is_a_file_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    (tmp_path / SETTINGS.data_directory).write_text("not a folder")
    with pytest.raises(failures.DataFolderNotCreatedError) as raised:
        data_directory(Environment.of_this_process(), SETTINGS.data_directory)
    assert "File exists" in str(raised.value)
    assert "may not write" not in str(raised.value)


@needs_permissions
@pytest.mark.parametrize("closed", ["folder", "home"])
def test_cannot_open_in_a_folder_that_cannot_be_searched_names_the_database_folder(
    tmp_path: Path, closed: str
) -> None:
    home = tmp_path / "share"
    folder = home / SETTINGS.data_directory
    folder.mkdir(parents=True)
    path = folder / SETTINGS.database_file
    error = coded(sqlite3.OperationalError, "unable to open database file", sqlite3.SQLITE_CANTOPEN)
    (folder if closed == "folder" else home).chmod(0)
    try:
        with (
            pytest.raises(failures.DataFolderNotOpenedError) as raised,
            failures.reported_as_tq_errors(path, SETTINGS),
        ):
            raise error
        assert str(folder) in str(raised.value)  # the database's own folder, in both cases
    finally:
        home.chmod(stat.S_IRWXU)
        folder.chmod(stat.S_IRWXU)


def test_a_failed_file_message_says_what_to_do(tmp_path: Path) -> None:
    error = failures.DatabaseFailedError(tmp_path / "tq.db", "disk I/O error")
    assert "try again" in str(error).lower()


@needs_permissions
def test_an_unreadable_database_file_is_data_not_writable(db_path: Path) -> None:
    db_path.chmod(0)
    with pytest.raises(failures.DataNotWritableError):
        open_and_list(db_path)
