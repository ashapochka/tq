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
        raise sqlite3.OperationalError("disk I/O error")
    assert str(path) in str(raised.value)
    assert "disk I/O error" in str(raised.value)


def test_a_busy_database_is_reported_with_the_timeout_of_the_settings(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    with (
        pytest.raises(failures.DatabaseBusyError) as raised,
        failures.reported_as_tq_errors(path, replace(SETTINGS, busy_timeout_seconds=2.5)),
    ):
        raise sqlite3.OperationalError("database is locked")
    assert "2.5 seconds" in str(raised.value)
    assert failures.DatabaseBusyError(path, 2.5).args == raised.value.args


def test_a_text_file_error_is_reported_with_the_command_of_the_settings(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    with (
        pytest.raises(failures.NotADatabaseError) as raised,
        failures.reported_as_tq_errors(path, replace(SETTINGS, command="tqx")),
    ):
        raise sqlite3.DatabaseError("file is not a database")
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
    "detail", ["disk I/O error", "unable to open database file", "database or disk is full"]
)
def test_named_input_output_failures_are_reported(tmp_path: Path, detail: str) -> None:
    with (
        pytest.raises(failures.DatabaseFailedError, match=detail),
        failures.reported_as_tq_errors(tmp_path / "tq.db", SETTINGS),
    ):
        raise sqlite3.OperationalError(detail)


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


def test_a_failed_file_message_says_what_to_do(tmp_path: Path) -> None:
    error = failures.DatabaseFailedError(tmp_path / "tq.db", "disk I/O error")
    assert "try again" in str(error).lower()


@needs_permissions
def test_an_unreadable_database_file_is_data_not_writable(db_path: Path) -> None:
    db_path.chmod(0)
    with pytest.raises(failures.DataNotWritableError):
        open_and_list(db_path)
