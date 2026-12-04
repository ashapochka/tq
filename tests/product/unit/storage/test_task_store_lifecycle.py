"""Tests of marking tasks done, moving them to the bin, and restoring them, and of schema 3."""

import sqlite3
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from qa_lib.old_database import EARLIER_TITLES, build_version_2_database
from support import crash_writer
from support.configuration import configured_settings
from tq.domain.errors import TaskInBinError, UnknownTaskError
from tq.domain.priority import Priority
from tq.domain.task import Task
from tq.storage.task_changes import TaskChanges
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
LATER = NOW + timedelta(hours=2)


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


def version_and_columns(db_path: Path) -> tuple[int, list[str]]:
    connection = sqlite3.connect(db_path)
    try:
        version = int(connection.execute("PRAGMA user_version").fetchone()[0])
        return version, [row[1] for row in connection.execute("PRAGMA table_info(tasks)")]
    finally:
        connection.close()


# --- schema version 3 --------------------------------------------------------


def test_a_new_database_has_both_new_columns_and_version_3(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    TaskStore(db_path, SETTINGS).close()
    version, columns = version_and_columns(db_path)
    assert version == 3
    assert {"completed_utc", "removed_utc"} <= set(columns)


def test_a_version_2_database_is_upgraded_keeping_every_task_active(db_path: Path) -> None:
    build_version_2_database(db_path)
    store = TaskStore(db_path, SETTINGS)
    tasks = store.all_tasks()
    store.close()
    assert [task.title for task in tasks] == list(EARLIER_TITLES)
    assert all(task.is_active for task in tasks)
    assert all(task.priority is Priority.MEDIUM for task in tasks)
    assert tasks[1].due is not None  # the due time of the second earlier task survived
    version, columns = version_and_columns(db_path)
    assert version == 3
    assert {"completed_utc", "removed_utc"} <= set(columns)


def test_an_interrupted_version_2_upgrade_leaves_a_database_that_still_opens(
    db_path: Path,
) -> None:
    build_version_2_database(db_path)
    crash_writer.kill_migration_midway()
    assert version_and_columns(db_path)[0] == 2  # nothing was half applied
    store = TaskStore(db_path, SETTINGS)
    assert [task.title for task in store.all_tasks()] == list(EARLIER_TITLES)
    store.close()
    assert version_and_columns(db_path)[0] == 3


# --- complete ---------------------------------------------------------------


def test_complete_marks_the_task_done_at_the_given_time(store: TaskStore) -> None:
    (outcome,) = store.changes.complete([2], LATER)
    assert outcome.changed is True
    assert outcome.task.completed == LATER
    assert by_id(store)[2].completed == LATER
    assert by_id(store)[1].is_active
    assert by_id(store)[3].is_active


def test_complete_reports_each_task_in_the_order_given(store: TaskStore) -> None:
    outcomes = store.changes.complete([3, 1], LATER)
    assert [outcome.task.id for outcome in outcomes] == [3, 1]


def test_complete_twice_changes_nothing_and_keeps_the_first_time(store: TaskStore) -> None:
    store.changes.complete([1], NOW)
    (outcome,) = store.changes.complete([1], LATER)
    assert outcome.changed is False
    assert outcome.task.completed == NOW
    assert by_id(store)[1].completed == NOW


def test_complete_counts_a_repeated_id_once(store: TaskStore) -> None:
    outcomes = store.changes.complete([1, 1], LATER)
    assert [outcome.task.id for outcome in outcomes] == [1]


def test_complete_with_an_unknown_id_changes_nothing(store: TaskStore) -> None:
    with pytest.raises(UnknownTaskError) as caught:
        store.changes.complete([1, 7, 9], LATER)
    assert caught.value.ids == [7, 9]
    assert all(task.is_active for task in store.all_tasks())


def test_complete_with_a_task_in_the_bin_changes_nothing(store: TaskStore) -> None:
    store.changes.remove([2], NOW)
    with pytest.raises(TaskInBinError) as caught:
        store.changes.complete([1, 2], LATER)
    assert caught.value.ids == [2]
    assert by_id(store)[1].is_active


def test_an_unknown_id_is_reported_before_a_task_in_the_bin(store: TaskStore) -> None:
    store.changes.remove([2], NOW)
    with pytest.raises(UnknownTaskError):
        store.changes.complete([2, 7], LATER)


def test_complete_with_no_ids_does_nothing(store: TaskStore) -> None:
    assert store.changes.complete([], LATER) == []


def test_complete_rejects_a_time_without_a_zone(store: TaskStore) -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        store.changes.complete([1], datetime(2026, 11, 24, 10, 0))


# --- remove ------------------------------------------------------------------


def test_remove_moves_the_task_to_the_bin_and_keeps_it(store: TaskStore) -> None:
    (outcome,) = store.changes.remove([1], LATER)
    assert outcome.changed is True
    assert outcome.task.removed == LATER
    task = by_id(store)[1]
    assert task.is_removed
    assert task.title == "first"


def test_remove_twice_changes_nothing_and_keeps_the_first_time(store: TaskStore) -> None:
    store.changes.remove([1], NOW)
    (outcome,) = store.changes.remove([1], LATER)
    assert outcome.changed is False
    assert by_id(store)[1].removed == NOW


def test_remove_keeps_a_done_task_done(store: TaskStore) -> None:
    store.changes.complete([1], NOW)
    store.changes.remove([1], LATER)
    task = by_id(store)[1]
    assert task.is_done
    assert task.is_removed
    assert task.completed == NOW


def test_remove_with_an_unknown_id_changes_nothing(store: TaskStore) -> None:
    with pytest.raises(UnknownTaskError) as caught:
        store.changes.remove([1, 7], LATER)
    assert caught.value.ids == [7]
    assert not by_id(store)[1].is_removed


# --- restore -----------------------------------------------------------------


def test_restore_takes_a_task_out_of_the_bin(store: TaskStore) -> None:
    store.changes.remove([1], NOW)
    (outcome,) = store.changes.restore([1])
    assert outcome.changed is True
    assert outcome.task.removed is None
    assert by_id(store)[1].is_active


def test_restore_does_not_undo_done(store: TaskStore) -> None:
    store.changes.complete([1], NOW)
    store.changes.remove([1], LATER)
    store.changes.restore([1])
    task = by_id(store)[1]
    assert task.is_done
    assert task.completed == NOW
    assert not task.is_removed


def test_restore_of_a_task_not_in_the_bin_changes_nothing(store: TaskStore) -> None:
    (outcome,) = store.changes.restore([1])
    assert outcome.changed is False
    assert by_id(store)[1].is_active


def test_restore_with_an_unknown_id_changes_nothing(store: TaskStore) -> None:
    store.changes.remove([1], NOW)
    with pytest.raises(UnknownTaskError) as caught:
        store.changes.restore([1, 7])
    assert caught.value.ids == [7]
    assert by_id(store)[1].is_removed


# --- undo_done ---------------------------------------------------------------


def test_undo_done_clears_only_the_completion(store: TaskStore) -> None:
    before = by_id(store)[2]
    store.changes.complete([2], NOW)
    (outcome,) = store.changes.undo_done([2])
    assert outcome.changed is True
    assert outcome.task.completed is None
    after = by_id(store)[2]
    # The whole task is compared, so any field the undo touched besides the completion shows.
    assert after == before


def test_undo_done_of_a_task_that_is_not_done_changes_nothing(store: TaskStore) -> None:
    (outcome,) = store.changes.undo_done([1])
    assert outcome.changed is False
    assert by_id(store)[1].is_active


def test_undo_done_reports_each_task_in_the_order_given(store: TaskStore) -> None:
    store.changes.complete([1, 3], NOW)
    outcomes = store.changes.undo_done([3, 2, 1])
    assert [(o.task.id, o.changed) for o in outcomes] == [(3, True), (2, False), (1, True)]


def test_undo_done_counts_a_repeated_id_once(store: TaskStore) -> None:
    store.changes.complete([1], NOW)
    outcomes = store.changes.undo_done([1, 1])
    assert [o.task.id for o in outcomes] == [1]


def test_undo_done_with_an_unknown_id_changes_nothing(store: TaskStore) -> None:
    store.changes.complete([1], NOW)
    with pytest.raises(UnknownTaskError) as caught:
        store.changes.undo_done([1, 7])
    assert caught.value.ids == [7]
    assert by_id(store)[1].completed == NOW


def test_undo_done_with_a_task_in_the_bin_changes_nothing(store: TaskStore) -> None:
    store.changes.complete([1, 2], NOW)
    store.changes.remove([2], LATER)
    with pytest.raises(TaskInBinError) as caught:
        store.changes.undo_done([1, 2])
    assert caught.value.ids == [2]
    assert by_id(store)[1].completed == NOW
    assert by_id(store)[2].completed == NOW


def test_complete_still_refuses_a_task_in_the_bin_through_the_domain_check(
    store: TaskStore,
) -> None:
    """Passes by design: a boundary guard on the refusal that D1 moves into state_rules."""
    store.changes.remove([3], NOW)
    with pytest.raises(TaskInBinError) as caught:
        store.changes.complete([3, 1], LATER)
    assert caught.value.ids == [3]
    assert by_id(store)[1].is_active


# --- all or nothing ----------------------------------------------------------


class FailsOnTheSecondUpdate:
    """A connection that stops working at the second UPDATE, as a power cut would."""

    def __init__(self, real: sqlite3.Connection) -> None:
        self._real = real
        self._updates = 0

    def execute(self, sql: str, *args: object) -> sqlite3.Cursor:
        if sql.lstrip().upper().startswith("UPDATE"):
            self._updates += 1
            if self._updates == 2:
                raise RuntimeError("power cut")
        return self._real.execute(sql, *args)

    def __getattr__(self, name: str) -> object:
        return getattr(self._real, name)


@pytest.mark.parametrize("operation", ["complete", "remove"])
def test_a_failure_halfway_leaves_every_task_as_it_was(
    store: TaskStore, db_path: Path, operation: str
) -> None:
    real = store._connection
    working = store.changes
    store.changes = TaskChanges(FailsOnTheSecondUpdate(real), db_path, SETTINGS)
    with pytest.raises(RuntimeError, match="power cut"):
        getattr(store.changes, operation)([1, 2, 3], LATER)
    store.changes = working
    assert all(task.is_active for task in store.all_tasks())


def test_a_failed_restore_halfway_leaves_every_task_in_the_bin(
    store: TaskStore, db_path: Path
) -> None:
    store.changes.remove([1, 2, 3], NOW)
    real = store._connection
    working = store.changes
    store.changes = TaskChanges(FailsOnTheSecondUpdate(real), db_path, SETTINGS)
    with pytest.raises(RuntimeError, match="power cut"):
        store.changes.restore([1, 2, 3])
    store.changes = working
    assert all(task.is_removed for task in store.all_tasks())
