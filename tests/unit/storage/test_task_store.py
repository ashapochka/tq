"""Tests of TaskStore: the SQLite-backed store of tasks."""

import sqlite3
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from support.configuration import configured_settings
from support.old_database import EARLIER_TITLES, build_version_1_database
from tq.domain.priority import Priority
from tq.domain.task import Task
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
DUE = datetime(2026, 11, 25, 9, 0, tzinfo=UTC)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "data" / "tq.db"


@pytest.fixture
def store(db_path: Path) -> Iterator[TaskStore]:
    db_path.parent.mkdir(parents=True)
    opened = TaskStore(db_path, SETTINGS)
    yield opened
    opened.close()


def test_every_commit_is_synchronized_to_disk_in_write_ahead_log_mode(store: TaskStore) -> None:
    """A committed task must survive a power cut: full synchronization, write-ahead log."""
    connection = store._connection
    assert connection.execute("PRAGMA synchronous").fetchone()[0] == 2  # 2 is FULL
    assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"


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
    TaskStore(db_path, SETTINGS).close()
    assert db_path.is_file()


def test_database_uses_write_ahead_logging(store: TaskStore, db_path: Path) -> None:
    assert pragma(db_path, "journal_mode") == "wal"


def test_connection_is_fully_synchronous(store: TaskStore) -> None:
    assert store._connection.execute("PRAGMA synchronous").fetchone()[0] == 2  # FULL


def test_connection_waits_for_a_busy_database(store: TaskStore) -> None:
    wait_ms = int(SETTINGS.busy_timeout_seconds * 1000)
    assert store._connection.execute("PRAGMA busy_timeout").fetchone()[0] == wait_ms


def test_the_wait_for_a_busy_database_is_the_one_in_the_settings(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    slow = TaskStore(db_path, replace(SETTINGS, busy_timeout_seconds=2.5))
    try:
        assert slow._connection.execute("PRAGMA busy_timeout").fetchone()[0] == 2500
    finally:
        slow.close()


def test_schema_version_is_three(store: TaskStore, db_path: Path) -> None:
    assert pragma(db_path, "user_version") == 3


def test_reopening_keeps_data_and_version(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    first = TaskStore(db_path, SETTINGS)
    first.add("kept", None, NOW)
    first.close()
    second = TaskStore(db_path, SETTINGS)
    second.close()
    assert [row["title"] for row in rows(db_path)] == ["kept"]
    assert pragma(db_path, "user_version") == 3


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
    # The database's own check refuses the title. That is a broken caller contract (the
    # service validates titles first), not a failure the user can fix, so storage leaves
    # it alone (ADR-16 rule 3).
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
    closed = TaskStore(db_path, SETTINGS)
    closed.close()
    with pytest.raises(sqlite3.ProgrammingError):
        closed.add("x", None, NOW)


# --- reading the tasks back ---------------------------------------------------


def test_an_empty_database_has_no_tasks(store: TaskStore) -> None:
    assert store.all_tasks() == []


def test_tasks_come_back_in_id_order(store: TaskStore) -> None:
    for number in range(5):
        store.add(f"task {number}", None, NOW)
    tasks = store.all_tasks()
    assert [task.id for task in tasks] == sorted(task.id for task in tasks)
    assert [task.title for task in tasks] == [f"task {number}" for number in range(5)]


def test_every_field_round_trips(store: TaskStore) -> None:
    added = [
        store.add("plain", None, NOW),
        store.add("dated", DUE, NOW),
        store.add("urgent", DUE, NOW, Priority.HIGH),
        store.add("whenever", None, NOW, Priority.LOW),
        store.add("call mom & dad (urgent!)", None, NOW),
        store.add("naïve ünïcode — title ✓", None, NOW),
    ]
    assert store.all_tasks() == added


def test_times_come_back_timezone_aware_in_utc(store: TaskStore) -> None:
    store.add("dated", DUE, NOW)
    (task,) = store.all_tasks()
    assert task.due is not None
    assert task.due.utcoffset() == timedelta(0)
    assert task.created.utcoffset() == timedelta(0)
    assert (task.due, task.created) == (DUE, NOW)


def test_a_task_written_by_the_first_version_reads_as_medium_priority(db_path: Path) -> None:
    build_version_1_database(db_path)
    store = TaskStore(db_path, SETTINGS)
    try:
        tasks = store.all_tasks()
    finally:
        store.close()
    assert [task.title for task in tasks] == list(EARLIER_TITLES)
    assert [task.priority for task in tasks] == [Priority.MEDIUM, Priority.MEDIUM]
    assert tasks[0].due is None
    assert tasks[1].due is not None


def test_reading_does_not_change_the_stored_data(store: TaskStore, db_path: Path) -> None:
    store.add("a", DUE, NOW, Priority.HIGH)
    store.add("b", None, NOW)
    before = [dict(row) for row in rows(db_path)]
    for _ in range(3):
        store.all_tasks()
    assert [dict(row) for row in rows(db_path)] == before


def test_a_closed_store_cannot_be_read(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    closed = TaskStore(db_path, SETTINGS)
    closed.close()
    with pytest.raises(sqlite3.ProgrammingError):
        closed.all_tasks()
