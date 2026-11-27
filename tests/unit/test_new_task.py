"""Tests of ``check_new_task`` and ``TaskService.store_new_task``: check first, store after."""

import sqlite3
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.errors import InvalidPriorityError, InvalidTitleError, UnrecognizedDueError
from tq.domain.priority import Priority
from tq.domain.task import Task
from tq.service.tasks import NewTask, TaskService, check_new_task
from tq.storage.task_store import TaskStore

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "tq.db"


@pytest.fixture
def service(db_path: Path) -> Iterator[TaskService]:
    created = TaskService(TaskStore(db_path, SETTINGS), SETTINGS)
    yield created
    created.close()


def stored_rows(db_path: Path) -> list[tuple[str, int | None, int]]:
    connection = sqlite3.connect(db_path)
    try:
        return list(connection.execute("SELECT title, due_utc, priority FROM tasks ORDER BY id"))
    finally:
        connection.close()


# --- check_new_task ----------------------------------------------------------------


def test_a_checked_task_has_a_clean_title_a_due_moment_and_a_priority() -> None:
    new = check_new_task("  call dentist \n", "+2h", NOW, "high", SETTINGS)
    assert new == NewTask(
        title="call dentist", due=NOW + timedelta(hours=2), priority=Priority.HIGH
    )


def test_a_task_without_due_text_or_priority_text_has_no_due_moment_and_medium_priority() -> None:
    new = check_new_task("buy milk", None, NOW, None, SETTINGS)
    assert new == NewTask(title="buy milk", due=None, priority=Priority.MEDIUM)


def test_the_title_is_checked_first() -> None:
    with pytest.raises(InvalidTitleError):
        check_new_task("   ", "blah", NOW, "urgent", SETTINGS)


def test_the_priority_is_checked_before_the_due_text() -> None:
    with pytest.raises(InvalidPriorityError):
        check_new_task("call", "blah", NOW, "urgent", SETTINGS)


def test_the_due_text_is_checked_last() -> None:
    with pytest.raises(UnrecognizedDueError):
        check_new_task("call", "blah", NOW, "high", SETTINGS)


def test_a_title_of_control_characters_only_is_refused() -> None:
    with pytest.raises(InvalidTitleError):
        check_new_task("\t\x01", None, NOW, None, SETTINGS)


def test_a_new_task_is_a_frozen_value() -> None:
    new = NewTask(title="x", due=None, priority=Priority.LOW)
    with pytest.raises(AttributeError):
        new.title = "y"


# --- TaskService.store_new_task -----------------------------------------------------


def test_store_new_task_stores_the_checked_task_and_returns_it(
    service: TaskService, db_path: Path
) -> None:
    due = NOW + timedelta(hours=2)
    task = service.store_new_task(NewTask("call dentist", due, Priority.HIGH), NOW)
    assert task == Task(
        id=task.id, title="call dentist", due=due, created=NOW, priority=Priority.HIGH
    )
    assert stored_rows(db_path) == [("call dentist", int(due.timestamp()), 1)]


def test_store_new_task_stores_a_task_without_a_due_moment(
    service: TaskService, db_path: Path
) -> None:
    task = service.store_new_task(NewTask("buy milk", None, Priority.MEDIUM), NOW)
    assert task.due is None
    assert stored_rows(db_path) == [("buy milk", None, 2)]


def test_add_task_still_checks_and_stores_in_one_call(service: TaskService, db_path: Path) -> None:
    task = service.add_task(" write report ", "+1h", NOW, "l")
    assert (task.title, task.priority) == ("write report", Priority.LOW)
    assert stored_rows(db_path) == [
        ("write report", int((NOW + timedelta(hours=1)).timestamp()), 3)
    ]
    with pytest.raises(InvalidTitleError):
        service.add_task("  ", None, NOW)
    assert len(stored_rows(db_path)) == 1
