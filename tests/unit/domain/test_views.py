"""Tests of the three views of the task list: active, done and the bin."""

from datetime import datetime, timedelta, timezone

from tq.domain.priority import Priority
from tq.domain.task import Task
from tq.domain.views import View, select

BASE = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)
CREATED = datetime(2026, 1, 1, tzinfo=timezone.utc)


def at(hours: int) -> datetime:
    return BASE + timedelta(hours=hours)


def make(
    id: int,
    priority: Priority = Priority.MEDIUM,
    completed: int | None = None,
    removed: int | None = None,
) -> Task:
    return Task(
        id=id,
        title=f"t{id}",
        due=None,
        created=CREATED,
        priority=priority,
        completed=None if completed is None else at(completed),
        removed=None if removed is None else at(removed),
    )


def ids(tasks: list[Task]) -> list[int]:
    return [task.id for task in tasks]


def test_the_active_view_has_only_active_tasks_most_urgent_first() -> None:
    tasks = [make(1), make(2, Priority.HIGH), make(3, completed=1), make(4, removed=1)]
    assert ids(select(tasks, View.ACTIVE)) == [2, 1]


def test_the_done_view_has_done_tasks_latest_first_and_leaves_out_removed_ones() -> None:
    tasks = [
        make(1, completed=1),
        make(2, completed=3),
        make(3, completed=2, removed=4),
        make(4),
    ]
    assert ids(select(tasks, View.DONE)) == [2, 1]


def test_the_bin_view_has_removed_tasks_latest_first_whether_or_not_done() -> None:
    tasks = [make(1, removed=1), make(2, completed=1, removed=3), make(3, removed=2), make(4)]
    assert ids(select(tasks, View.BIN)) == [2, 3, 1]


def test_every_view_of_an_empty_collection_is_empty() -> None:
    for view in View:
        assert select([], view) == []


def test_select_leaves_the_input_unchanged() -> None:
    tasks = [make(2), make(1)]
    select(tasks, View.ACTIVE)
    assert ids(tasks) == [2, 1]
