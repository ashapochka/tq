"""Deterministic tests of the paths that normally only happen under a race.

Switching a new database to write-ahead logging can be refused at once with
"database is locked" when another program is doing the same. That is hard to
trigger on demand, so these tests make the connection say so on purpose.
"""

import sqlite3
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from support.configuration import configured_settings
from support.sqlite_errors import coded
from tq.storage import connection as storage_connection
from tq.storage.connection import transaction
from tq.storage.failures import DatabaseBusyError, DatabaseFailedError
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()


class LockedOnWal:
    """A connection that refuses the first few attempts to switch to WAL mode."""

    def __init__(self, real: sqlite3.Connection, failures: int, message: str, code: int) -> None:
        self._real = real
        self.failures = failures
        self._message = message
        self._code = code

    def execute(self, sql: str, *args: object) -> sqlite3.Cursor:
        if "journal_mode = WAL" in sql and self.failures > 0:
            self.failures -= 1
            raise coded(sqlite3.OperationalError, self._message, self._code)
        return self._real.execute(sql, *args)

    def __getattr__(self, name: str) -> object:
        return getattr(self._real, name)


def _make_connect_refuse(
    monkeypatch: pytest.MonkeyPatch,
    failures: int,
    message: str = "database is locked",
    code: int = sqlite3.SQLITE_BUSY,
) -> list[LockedOnWal]:
    created: list[LockedOnWal] = []
    real_connect = sqlite3.connect

    def connect(*args: object, **kwargs: object) -> LockedOnWal:
        wrapper = LockedOnWal(real_connect(*args, **kwargs), failures, message, code)
        created.append(wrapper)
        return wrapper

    monkeypatch.setattr(storage_connection.sqlite3, "connect", connect)
    return created


def assert_connection_closed(connection: LockedOnWal) -> None:
    """A store that failed to open must not leave its database connection open."""
    with pytest.raises(sqlite3.ProgrammingError):
        connection.execute("SELECT 1")


def test_enable_write_ahead_log_switches_a_file_in_rollback_journal_mode(tmp_path: Path) -> None:
    connection = sqlite3.connect(tmp_path / "tq.db", isolation_level=None)
    try:
        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
        storage_connection.enable_write_ahead_log(connection, 1.0)
        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    finally:
        connection.close()


def test_a_refused_switch_to_wal_is_retried_until_it_works(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    created = _make_connect_refuse(monkeypatch, failures=3)
    store = TaskStore(tmp_path / "tq.db", SETTINGS)
    try:
        assert created[0].failures == 0  # it was refused three times, then succeeded
        assert store._connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    finally:
        store.close()


def test_the_retry_gives_up_when_the_busy_timeout_has_passed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    created = _make_connect_refuse(monkeypatch, failures=10**6)
    with pytest.raises(DatabaseBusyError) as raised:
        TaskStore(tmp_path / "tq.db", replace(SETTINGS, busy_timeout_seconds=0.1))
    cause = raised.value.__cause__
    assert getattr(cause, "sqlite_errorcode", None) == sqlite3.SQLITE_BUSY
    assert_connection_closed(created[0])


def test_a_busy_coded_refusal_is_retried_whatever_its_wording(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    created = _make_connect_refuse(monkeypatch, failures=3, message="try later")
    store = TaskStore(tmp_path / "tq.db", SETTINGS)
    try:
        assert created[0].failures == 0
    finally:
        store.close()


def test_an_error_other_than_a_lock_is_not_retried(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    created = _make_connect_refuse(
        monkeypatch, failures=1, message="disk I/O error", code=sqlite3.SQLITE_IOERR
    )
    with pytest.raises(DatabaseFailedError, match="disk I/O"):
        TaskStore(tmp_path / "tq.db", SETTINGS)
    assert created[0].failures == 0  # exactly one attempt, no retry
    assert_connection_closed(created[0])


def test_a_failure_after_sqlite_already_ended_the_transaction_is_still_reported(
    tmp_path: Path,
) -> None:
    store = TaskStore(tmp_path / "tq.db", SETTINGS)

    def fail_after_sqlite_ended_the_transaction() -> None:
        with transaction(store._connection):
            store._connection.execute("ROLLBACK")  # SQLite ended it, as it can on some errors
            raise RuntimeError("boom")

    try:
        with pytest.raises(RuntimeError, match="boom"):
            fail_after_sqlite_ended_the_transaction()
        assert store.add("still works", None, datetime.now(UTC)).id == 1
    finally:
        store.close()
