"""Tests of the done and removed state of a task, and of Outcome."""

from datetime import datetime, timezone

from tq.domain.task import Outcome, Task

CREATED = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)
LATER = datetime(2026, 11, 24, 10, 0, tzinfo=timezone.utc)


def make(completed: datetime | None = None, removed: datetime | None = None) -> Task:
    return Task(id=1, title="t", due=None, created=CREATED, completed=completed, removed=removed)


def test_a_new_task_is_active_and_neither_done_nor_removed() -> None:
    task = make()
    assert task.is_active
    assert not task.is_done
    assert not task.is_removed


def test_a_task_with_a_completion_time_is_done_and_not_active() -> None:
    task = make(completed=LATER)
    assert task.is_done
    assert not task.is_removed
    assert not task.is_active


def test_a_task_with_a_removal_time_is_removed_and_not_active() -> None:
    task = make(removed=LATER)
    assert task.is_removed
    assert not task.is_done
    assert not task.is_active


def test_a_task_can_be_both_done_and_removed() -> None:
    task = make(completed=CREATED, removed=LATER)
    assert task.is_done
    assert task.is_removed
    assert not task.is_active


def test_the_state_fields_default_to_none() -> None:
    task = Task(id=1, title="t", due=None, created=CREATED)
    assert task.completed is None
    assert task.removed is None


def test_an_outcome_carries_the_task_and_whether_it_changed() -> None:
    task = make()
    assert Outcome(task, True).task is task
    assert Outcome(task, True).changed is True
    assert Outcome(task, False).changed is False
