"""Tests of checking and erasing tasks in the bin (design D3, B-15)."""

from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.errors import TaskNotInBinError, UnknownTaskError
from tq.domain.task import Task
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "data" / "tq.db"


@pytest.fixture
def store(db_path: Path) -> Iterator[TaskStore]:
    db_path.parent.mkdir(parents=True)
    opened = TaskStore(db_path, SETTINGS)
    for title in ("first", "second", "third"):
        opened.add(title, None, NOW)
    yield opened
    opened.close()


def by_id(store: TaskStore) -> dict[int, Task]:
    return {task.id: task for task in store.all_tasks()}


@pytest.mark.parametrize("operation", ["bin_tasks", "purge"])
def test_the_tasks_are_returned_in_the_order_given(store: TaskStore, operation: str) -> None:
    store.changes.remove([1, 2, 3], NOW)
    tasks = getattr(store.changes, operation)([3, 1])
    assert [task.id for task in tasks] == [3, 1]


@pytest.mark.parametrize("operation", ["bin_tasks", "purge"])
def test_a_repeated_id_counts_once(store: TaskStore, operation: str) -> None:
    store.changes.remove([1], NOW)
    tasks = getattr(store.changes, operation)([1, 1])
    assert [task.id for task in tasks] == [1]


@pytest.mark.parametrize("operation", ["bin_tasks", "purge"])
def test_an_unknown_id_is_refused_and_nothing_is_erased(store: TaskStore, operation: str) -> None:
    store.changes.remove([1], NOW)
    with pytest.raises(UnknownTaskError) as caught:
        getattr(store.changes, operation)([1, 7])
    assert caught.value.ids == [7]
    assert set(by_id(store)) == {1, 2, 3}


@pytest.mark.parametrize("operation", ["bin_tasks", "purge"])
def test_a_task_not_in_the_bin_is_refused_and_nothing_is_erased(
    store: TaskStore, operation: str
) -> None:
    store.changes.remove([1, 3], NOW)
    with pytest.raises(TaskNotInBinError) as caught:
        getattr(store.changes, operation)([3, 2, 1])
    assert caught.value.ids == [2]
    assert set(by_id(store)) == {1, 2, 3}


def test_bin_tasks_erases_nothing(store: TaskStore) -> None:
    store.changes.remove([1], NOW)
    store.changes.bin_tasks([1])
    assert set(by_id(store)) == {1, 2, 3}


def test_purge_erases_only_the_named_tasks(store: TaskStore) -> None:
    store.changes.remove([1, 2], NOW)
    erased = store.changes.purge([2])
    assert [task.title for task in erased] == ["second"]
    assert set(by_id(store)) == {1, 3}


def test_with_no_ids_nothing_happens(store: TaskStore) -> None:
    assert store.changes.bin_tasks([]) == []
    assert store.changes.purge([]) == []
    assert set(by_id(store)) == {1, 2, 3}


def test_the_number_of_a_purged_task_is_not_used_again(store: TaskStore) -> None:
    store.changes.remove([3], NOW)
    store.changes.purge([3])
    added = store.add("fourth", None, NOW)
    assert added.id == 4
