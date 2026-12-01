"""Tests of giving tasks a new due time, and of reading tasks by ID (design D4)."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.errors import TaskInBinError, UnknownTaskError
from tq.domain.priority import Priority
from tq.domain.task import Task
from tq.storage.reminders import claim_due_tasks
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
LATER = NOW + timedelta(hours=2)
NEW_DUE = NOW + timedelta(days=3)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "data" / "tq.db"


@pytest.fixture
def store(db_path: Path) -> Iterator[TaskStore]:
    db_path.parent.mkdir(parents=True)
    opened = TaskStore(db_path, SETTINGS)
    opened.add("first", LATER, NOW, Priority.HIGH)
    for title in ("second", "third"):
        opened.add(title, None, NOW)
    yield opened
    opened.close()


def by_id(store: TaskStore) -> dict[int, Task]:
    return {task.id: task for task in store.all_tasks()}


# --- reschedule -------------------------------------------------------------


def test_a_new_due_time_is_stored_and_returned(store: TaskStore) -> None:
    result = store.changes.reschedule([1, 2], NEW_DUE)
    assert [(task.id, task.due) for task in result] == [(1, NEW_DUE), (2, NEW_DUE)]
    assert by_id(store)[1].due == NEW_DUE
    assert by_id(store)[2].due == NEW_DUE
    assert by_id(store)[3].due is None


def test_none_removes_the_due_time(store: TaskStore) -> None:
    (task,) = store.changes.reschedule([1], None)
    assert task.due is None
    assert by_id(store)[1].due is None


def test_title_priority_and_creation_time_stay_as_they_were(store: TaskStore) -> None:
    before = by_id(store)[1]
    store.changes.reschedule([1], NEW_DUE)
    after = by_id(store)[1]
    assert (after.title, after.priority, after.created) == (
        before.title,
        before.priority,
        before.created,
    )
    assert after.priority is Priority.HIGH


def test_the_reminded_mark_is_cleared_so_the_task_is_reminded_again(
    store: TaskStore, db_path: Path
) -> None:
    assert [task.id for task in claim_due_tasks(db_path, LATER + timedelta(hours=1), SETTINGS)] == [
        1
    ]
    assert claim_due_tasks(db_path, LATER + timedelta(hours=1), SETTINGS) == []
    store.changes.reschedule([1], NEW_DUE)
    assert claim_due_tasks(db_path, NEW_DUE - timedelta(minutes=1), SETTINGS) == []
    claimed = claim_due_tasks(db_path, NEW_DUE + timedelta(minutes=1), SETTINGS)
    assert [task.id for task in claimed] == [1]


def test_only_the_named_tasks_lose_the_reminded_mark(store: TaskStore, db_path: Path) -> None:
    store.add("other", LATER, NOW)
    past_both = LATER + timedelta(hours=1)
    assert [t.id for t in claim_due_tasks(db_path, past_both, SETTINGS)] == [1, 4]
    store.changes.reschedule([1], NEW_DUE)
    claimed = claim_due_tasks(db_path, NEW_DUE + timedelta(minutes=1), SETTINGS)
    assert [task.id for task in claimed] == [1]


def test_a_repeated_id_counts_once_and_the_order_given_is_kept(store: TaskStore) -> None:
    result = store.changes.reschedule([3, 1, 3, 1], NEW_DUE)
    assert [task.id for task in result] == [3, 1]


def test_an_unknown_id_changes_nothing(store: TaskStore) -> None:
    before = store.all_tasks()
    with pytest.raises(UnknownTaskError) as caught:
        store.changes.reschedule([1, 9], NEW_DUE)
    assert caught.value.ids == [9]
    assert store.all_tasks() == before


def test_a_task_in_the_bin_changes_nothing(store: TaskStore) -> None:
    store.changes.remove([2], NOW)
    before = store.all_tasks()
    with pytest.raises(TaskInBinError) as caught:
        store.changes.reschedule([1, 2], NEW_DUE)
    assert caught.value.ids == [2]
    assert store.all_tasks() == before


def test_a_done_task_changes_nothing(store: TaskStore) -> None:
    from tq.domain.errors import TaskDoneError

    store.changes.complete([2], NOW)
    before = store.all_tasks()
    with pytest.raises(TaskDoneError) as caught:
        store.changes.reschedule([1, 2], NEW_DUE)
    assert caught.value.ids == [2]
    assert store.all_tasks() == before


def test_a_task_both_done_and_in_the_bin_is_refused_as_in_the_bin(store: TaskStore) -> None:
    store.changes.complete([2], NOW)
    store.changes.remove([2], NOW)
    with pytest.raises(TaskInBinError):
        store.changes.reschedule([2], NEW_DUE)


def test_the_bin_refusal_comes_before_the_done_one(store: TaskStore) -> None:
    store.changes.complete([1], NOW)
    store.changes.remove([3], NOW)
    with pytest.raises(TaskInBinError) as caught:
        store.changes.reschedule([1, 3], NEW_DUE)
    assert caught.value.ids == [3]


def test_unknown_comes_before_the_bin_and_done_refusals(store: TaskStore) -> None:
    store.changes.complete([1], NOW)
    with pytest.raises(UnknownTaskError):
        store.changes.reschedule([1, 9], NEW_DUE)


def test_a_naive_due_time_is_refused(store: TaskStore) -> None:
    before = store.all_tasks()
    with pytest.raises(ValueError, match="aware"):
        store.changes.reschedule([1], datetime(2026, 12, 1, 9, 0))
    assert store.all_tasks() == before


# --- find -------------------------------------------------------------------


def test_find_returns_the_tasks_in_the_order_given_and_a_repeated_id_once(
    store: TaskStore,
) -> None:
    assert [task.id for task in store.find([3, 1, 3, 2])] == [3, 1, 2]


def test_find_returns_tasks_in_any_state(store: TaskStore) -> None:
    store.changes.complete([1], NOW)
    store.changes.remove([2], NOW)
    found = store.find([1, 2, 3])
    assert [(task.is_done, task.is_removed) for task in found] == [
        (True, False),
        (False, True),
        (False, False),
    ]


def test_find_refuses_an_unknown_id_and_changes_nothing(store: TaskStore) -> None:
    before = store.all_tasks()
    with pytest.raises(UnknownTaskError) as caught:
        store.find([1, 8, 9])
    assert caught.value.ids == [8, 9]
    assert store.all_tasks() == before
