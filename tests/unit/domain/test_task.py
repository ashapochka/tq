"""Tests of the Task value object and the title rules."""

from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta, timezone

import pytest

from tq.domain.errors import InvalidTitleError, TqError
from tq.domain.priority import Priority
from tq.domain.task import Task, validate_title


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("write report", "write report"),
        ("  padded  ", "padded"),
        ("two  spaces inside", "two  spaces inside"),
        ("tab\tinside", "tab\tinside"),
        ("don't forget milk", "don't forget milk"),
        ("call mom & dad", "call mom & dad"),
    ],
)
def test_validate_title_trims_the_ends_and_keeps_the_inside(raw: str, expected: str) -> None:
    assert validate_title(raw) == expected


@pytest.mark.parametrize("raw", ["", "   ", "\t", "\n", " \t \n "])
def test_validate_title_rejects_an_empty_title(raw: str) -> None:
    with pytest.raises(InvalidTitleError):
        validate_title(raw)


def test_invalid_title_error_says_a_title_is_required() -> None:
    with pytest.raises(InvalidTitleError, match="title is required"):
        validate_title("  ")


def test_invalid_title_error_is_a_tq_error() -> None:
    assert issubclass(InvalidTitleError, TqError)


def test_task_holds_its_values() -> None:
    created = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)
    due = datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc)
    task = Task(id=3, title="write report", due=due, created=created)
    assert (task.id, task.title, task.due, task.created) == (3, "write report", due, created)


def test_task_without_a_due_time_has_none() -> None:
    created = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)
    assert Task(id=1, title="buy milk", due=None, created=created).due is None


def test_task_cannot_be_changed_after_creation() -> None:
    task = Task(id=1, title="x", due=None, created=datetime(2026, 1, 1, tzinfo=timezone.utc))
    with pytest.raises(FrozenInstanceError):
        task.title = "y"


def test_task_priority_defaults_to_medium() -> None:
    task = Task(id=1, title="x", due=None, created=datetime(2026, 1, 1, tzinfo=timezone.utc))
    assert task.priority is Priority.MEDIUM


def test_task_holds_a_given_priority() -> None:
    created = datetime(2026, 1, 1, tzinfo=timezone.utc)
    assert Task(id=1, title="x", due=None, created=created, priority=Priority.HIGH).priority is (
        Priority.HIGH
    )


# --- is_overdue ---------------------------------------------------------------

NOW = datetime(2026, 11, 24, 8, 0, 0, tzinfo=timezone.utc)


def task_due(due: datetime | None) -> Task:
    return Task(id=1, title="x", due=due, created=datetime(2026, 1, 1, tzinfo=timezone.utc))


@pytest.mark.parametrize(
    ("due", "expected"),
    [
        (None, False),  # no due time: never overdue
        (NOW + timedelta(seconds=1), False),
        (NOW + timedelta(days=400), False),
        (NOW, True),  # due exactly now counts as overdue
        (NOW - timedelta(seconds=1), True),
        (NOW - timedelta(days=400), True),
    ],
)
def test_is_overdue(due: datetime | None, expected: bool) -> None:
    assert task_due(due).is_overdue(NOW) is expected


def test_is_overdue_compares_moments_not_clock_readings() -> None:
    plus_three = timezone(timedelta(hours=3))
    same_moment_elsewhere = NOW.astimezone(plus_three)
    assert task_due(NOW).is_overdue(same_moment_elsewhere) is True
    assert task_due(NOW + timedelta(seconds=1)).is_overdue(same_moment_elsewhere) is False
