"""Tests of reading without the write lock (polish-task-id-form, design D4, B-104)."""

import sqlite3
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.errors import TaskNotInBinError
from tq.storage.connection import open_connection, read_transaction
from tq.storage.erasure import bin_tasks
from tq.storage.task_store import TaskStore

SETTINGS = replace(configured_settings(), busy_timeout_seconds=0.2)
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "data" / "tq.db"


@pytest.fixture
def store(db_path: Path) -> Iterator[TaskStore]:
    db_path.parent.mkdir(parents=True)
    opened = TaskStore(db_path, SETTINGS)
    for title in ("first", "second"):
        opened.add(title, None, NOW)
    opened.changes.remove([2], NOW)
    yield opened
    opened.close()


@pytest.fixture
def reader(store: TaskStore, db_path: Path) -> Iterator[sqlite3.Connection]:
    connection = open_connection(db_path, SETTINGS.busy_timeout_seconds)
    yield connection
    connection.close()


@pytest.fixture
def writer(store: TaskStore, db_path: Path) -> Iterator[sqlite3.Connection]:
    """Another program: it holds the write lock and has marked both tasks done, unsaved."""
    connection = sqlite3.connect(db_path, isolation_level=None)
    connection.execute("BEGIN IMMEDIATE")
    connection.execute("UPDATE tasks SET completed_utc = 1")
    yield connection
    connection.execute("ROLLBACK")
    connection.close()


def test_the_body_sees_one_snapshot(reader: sqlite3.Connection, db_path: Path) -> None:
    other = sqlite3.connect(db_path, isolation_level=None)
    try:
        with read_transaction(reader):
            before = reader.execute("SELECT count(*) FROM tasks").fetchone()[0]
            other.execute("INSERT INTO tasks (title, created_utc) VALUES ('late', 0)")
            after = reader.execute("SELECT count(*) FROM tasks").fetchone()[0]
        assert (before, after) == (2, 2)
        assert not reader.in_transaction
        assert reader.execute("SELECT count(*) FROM tasks").fetchone()[0] == 3
    finally:
        other.close()


def test_it_returns_at_once_while_another_connection_holds_the_write_lock(
    reader: sqlite3.Connection, writer: sqlite3.Connection
) -> None:
    with read_transaction(reader):
        done = reader.execute("SELECT count(*) FROM tasks WHERE completed_utc IS NOT NULL")
        assert done.fetchone()[0] == 0
    assert not reader.in_transaction


def test_an_exception_rolls_back_and_is_raised_again(reader: sqlite3.Connection) -> None:
    def fail_inside() -> None:
        with read_transaction(reader):
            assert reader.in_transaction
            raise ZeroDivisionError

    with pytest.raises(ZeroDivisionError):
        fail_inside()
    assert not reader.in_transaction


def test_find_answers_from_the_snapshot_under_a_write_lock(
    store: TaskStore, writer: sqlite3.Connection
) -> None:
    tasks = store.find([1])
    assert [task.id for task in tasks] == [1]
    assert tasks[0].completed is None


def test_bin_tasks_answers_from_the_snapshot_under_a_write_lock(
    reader: sqlite3.Connection, writer: sqlite3.Connection
) -> None:
    tasks = bin_tasks(reader, [2])
    assert [task.id for task in tasks] == [2]
    assert tasks[0].completed is None


def test_bin_tasks_still_refuses_a_task_not_in_the_bin_under_a_write_lock(
    reader: sqlite3.Connection, writer: sqlite3.Connection
) -> None:
    with pytest.raises(TaskNotInBinError) as caught:
        bin_tasks(reader, [1])
    assert caught.value.ids == [1]
