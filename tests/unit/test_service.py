"""Tests of TaskService: the steps behind each user action."""

import sqlite3
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from tq.domain.errors import DueTimeError, InvalidPriorityError, InvalidTitleError
from tq.domain.priority import Priority
from tq.domain.task import Task
from tq.service import TaskService, open_task_service
from tq.storage.paths import database_path
from tq.storage.task_store import TaskStore

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "tq.db"


@pytest.fixture
def service(db_path: Path) -> Iterator[TaskService]:
    created = TaskService(TaskStore(db_path))
    yield created
    created.close()


def stored_priorities(db_path: Path) -> list[int]:
    connection = sqlite3.connect(db_path)
    try:
        return [row[0] for row in connection.execute("SELECT priority FROM tasks ORDER BY id")]
    finally:
        connection.close()


def stored_titles(db_path: Path) -> list[str]:
    connection = sqlite3.connect(db_path)
    try:
        return [row[0] for row in connection.execute("SELECT title FROM tasks ORDER BY id")]
    finally:
        connection.close()


def test_add_task_without_a_due_time(service: TaskService, db_path: Path) -> None:
    task = service.add_task("buy milk", None, NOW)
    assert task == Task(id=task.id, title="buy milk", due=None, created=NOW)
    assert stored_titles(db_path) == ["buy milk"]


def test_the_title_is_trimmed(service: TaskService) -> None:
    assert service.add_task("  write report \n", None, NOW).title == "write report"


@pytest.mark.parametrize(
    ("due_text", "expected"),
    [
        ("+2h", NOW + timedelta(hours=2)),
        ("+1d", NOW + timedelta(days=1)),
        ("09:00", datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)),
        ("2026-11-25 09:00", datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc)),
    ],
)
def test_each_due_form_is_parsed_and_stored(
    due_text: str, expected: datetime, service: TaskService
) -> None:
    assert service.add_task("x", due_text, NOW).due == expected


def test_an_empty_title_is_rejected_and_nothing_is_stored(
    service: TaskService, db_path: Path
) -> None:
    with pytest.raises(InvalidTitleError):
        service.add_task("   ", None, NOW)
    assert stored_titles(db_path) == []


@pytest.mark.parametrize(
    "due_text", ["tomorrow at 9", "2020-01-01 09:00", "+0m", "2026-13-45 25:99"]
)
def test_a_bad_due_time_is_rejected_and_nothing_is_stored(
    due_text: str, service: TaskService, db_path: Path
) -> None:
    with pytest.raises(DueTimeError):
        service.add_task("write report", due_text, NOW)
    assert stored_titles(db_path) == []


def test_the_title_is_checked_before_the_due_time(service: TaskService) -> None:
    with pytest.raises(InvalidTitleError):
        service.add_task("", "not a time", NOW)


def test_a_failed_add_does_not_stop_later_adds(service: TaskService, db_path: Path) -> None:
    with pytest.raises(DueTimeError):
        service.add_task("bad", "nonsense", NOW)
    service.add_task("good", None, NOW)
    assert stored_titles(db_path) == ["good"]


def test_open_task_service_uses_the_default_database_location() -> None:
    opened = open_task_service()
    try:
        opened.add_task("in the default place", None, NOW)
    finally:
        opened.close()
    assert stored_titles(database_path()) == ["in the default place"]


def test_a_closed_service_cannot_add(db_path: Path) -> None:
    closed = TaskService(TaskStore(db_path))
    closed.close()
    with pytest.raises(sqlite3.ProgrammingError):
        closed.add_task("x", None, NOW)


# --- priority ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("priority_text", "expected"),
    [
        ("high", Priority.HIGH),
        ("L", Priority.LOW),
        ("1", Priority.HIGH),
        ("Medium", Priority.MEDIUM),
    ],
)
def test_priority_text_is_parsed_and_stored(
    priority_text: str, expected: Priority, service: TaskService, db_path: Path
) -> None:
    task = service.add_task("x", None, NOW, priority_text=priority_text)
    assert task.priority is expected
    assert stored_priorities(db_path) == [int(expected)]


def test_without_priority_text_the_task_is_medium(service: TaskService, db_path: Path) -> None:
    assert service.add_task("x", None, NOW).priority is Priority.MEDIUM
    assert stored_priorities(db_path) == [2]


def test_an_invalid_priority_is_rejected_and_nothing_is_stored(
    service: TaskService, db_path: Path
) -> None:
    with pytest.raises(InvalidPriorityError):
        service.add_task("x", None, NOW, priority_text="urgent")
    assert stored_titles(db_path) == []


def test_priority_works_together_with_a_due_time(service: TaskService) -> None:
    task = service.add_task("x", "+2h", NOW, priority_text="h")
    assert task.priority is Priority.HIGH
    assert task.due == NOW + timedelta(hours=2)


def test_the_title_is_checked_before_the_priority_and_the_priority_before_the_due_time(
    service: TaskService,
) -> None:
    with pytest.raises(InvalidTitleError):
        service.add_task("", "nonsense", NOW, priority_text="urgent")
    with pytest.raises(InvalidPriorityError):
        service.add_task("x", "nonsense", NOW, priority_text="urgent")
