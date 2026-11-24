"""Tests of TaskStore: the SQLite-backed store of tasks."""

import sqlite3
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from tq.domain.task import Task
from tq.storage.task_store import TaskStore

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)
DUE = datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "data" / "tq.db"


@pytest.fixture
def store(db_path: Path) -> Iterator[TaskStore]:
    db_path.parent.mkdir(parents=True)
    opened = TaskStore(db_path)
    yield opened
    opened.close()


def rows(db_path: Path) -> list[sqlite3.Row]:
    """Read every stored task with a separate connection, as another program would."""
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


def pragma(db_path: Path, name: str) -> object:
    connection = sqlite3.connect(db_path)
    try:
        return connection.execute(f"PRAGMA {name}").fetchone()[0]
    finally:
        connection.close()


# --- first run and settings ------------------------------------------------


def test_first_use_creates_the_database_file(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    assert not db_path.exists()
    TaskStore(db_path).close()
    assert db_path.is_file()


def test_database_uses_write_ahead_logging(store: TaskStore, db_path: Path) -> None:
    assert pragma(db_path, "journal_mode") == "wal"


def test_connection_is_fully_synchronous(store: TaskStore) -> None:
    assert store._connection.execute("PRAGMA synchronous").fetchone()[0] == 2  # FULL


def test_connection_waits_for_a_busy_database(store: TaskStore) -> None:
    assert store._connection.execute("PRAGMA busy_timeout").fetchone()[0] >= 1000


def test_schema_version_is_one(store: TaskStore, db_path: Path) -> None:
    assert pragma(db_path, "user_version") == 1


def test_reopening_keeps_data_and_version(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    first = TaskStore(db_path)
    first.add("kept", None, NOW)
    first.close()
    second = TaskStore(db_path)
    second.close()
    assert [row["title"] for row in rows(db_path)] == ["kept"]
    assert pragma(db_path, "user_version") == 1


# --- adding tasks ----------------------------------------------------------


def test_add_returns_the_stored_task(store: TaskStore) -> None:
    task = store.add("write report", DUE, NOW)
    assert task == Task(id=task.id, title="write report", due=DUE, created=NOW)
    assert task.id >= 1


def test_add_stores_due_and_created_as_utc_epoch_seconds(store: TaskStore, db_path: Path) -> None:
    store.add("write report", DUE, NOW)
    (row,) = rows(db_path)
    assert row["due_utc"] == int(DUE.timestamp())
    assert row["created_utc"] == int(NOW.timestamp())


def test_task_without_a_due_time_stores_null(store: TaskStore, db_path: Path) -> None:
    task = store.add("buy milk", None, NOW)
    (row,) = rows(db_path)
    assert row["due_utc"] is None
    assert task.due is None


def test_times_in_another_zone_are_stored_as_the_same_moment(
    store: TaskStore, db_path: Path
) -> None:
    plus_three = timezone(timedelta(hours=3))
    store.add("x", DUE.astimezone(plus_three), NOW.astimezone(plus_three))
    (row,) = rows(db_path)
    assert row["due_utc"] == int(DUE.timestamp())


def test_ids_strictly_increase(store: TaskStore) -> None:
    ids = [store.add(f"task {n}", None, NOW).id for n in range(5)]
    assert ids == sorted(ids)
    assert len(set(ids)) == 5


def test_an_id_is_not_reused_after_the_newest_task_is_deleted(
    store: TaskStore, db_path: Path
) -> None:
    store.add("first", None, NOW)
    newest = store.add("second", None, NOW)
    connection = sqlite3.connect(db_path)
    connection.execute("DELETE FROM tasks WHERE id = ?", (newest.id,))
    connection.commit()
    connection.close()
    assert store.add("third", None, NOW).id > newest.id


def test_the_database_itself_rejects_an_empty_title(store: TaskStore, db_path: Path) -> None:
    connection = sqlite3.connect(db_path)
    try:
        for bad in ("", "   ", "\t\n"):
            with pytest.raises(sqlite3.IntegrityError):
                connection.execute("INSERT INTO tasks (title, created_utc) VALUES (?, 0)", (bad,))
    finally:
        connection.close()


def test_a_failed_add_leaves_nothing_behind_and_the_store_still_works(
    store: TaskStore, db_path: Path
) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        store.add("   ", None, NOW)
    assert rows(db_path) == []
    assert store.add("fine", None, NOW).title == "fine"


def test_naive_times_are_a_programming_error(store: TaskStore) -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        store.add("x", datetime(2026, 11, 25, 9, 0), NOW)
    with pytest.raises(ValueError, match="timezone-aware"):
        store.add("x", None, datetime(2026, 11, 24, 8, 0))


def test_a_closed_store_cannot_be_used(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    closed = TaskStore(db_path)
    closed.close()
    with pytest.raises(sqlite3.ProgrammingError):
        closed.add("x", None, NOW)
