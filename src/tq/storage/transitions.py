"""Changing the state of stored tasks: done, not done, in the bin, back out of the bin.

Each function is one all-or-nothing transaction that reads the named tasks,
refuses the whole call if any of them cannot be changed, and only then writes.
"""

import sqlite3
from collections.abc import Sequence
from dataclasses import replace
from datetime import datetime

from tq.domain.state_rules import check_none_in_bin
from tq.domain.task import Outcome, Task
from tq.storage.connection import transaction
from tq.storage.epoch import from_epoch, to_epoch
from tq.storage.rows import load_tasks

_SET_COMPLETED = "UPDATE tasks SET completed_utc = ? WHERE id = ?"
_SET_REMOVED = "UPDATE tasks SET removed_utc = ? WHERE id = ?"


def complete(connection: sqlite3.Connection, ids: Sequence[int], now: datetime) -> list[Outcome]:
    """Mark tasks done, all or none; a task already done keeps its first time.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks to mark. A repeated ID counts once.
        now: The completion time. Must be timezone-aware.

    Returns:
        One outcome per distinct ID, in the order first given.

    Raises:
        ValueError: If ``now`` is not timezone-aware.
        UnknownTaskError: If any ID has no task. Nothing is changed.
        TaskInBinError: If any task is in the bin. Nothing is changed.
    """
    epoch = to_epoch(now, "now")
    with transaction(connection):
        tasks = load_tasks(connection, ids)
        check_none_in_bin(tasks)
        when = from_epoch(epoch)
        return [
            _stamp(
                connection, task, _SET_COMPLETED, epoch, task.is_done, replace(task, completed=when)
            )
            for task in tasks
        ]


def remove(connection: sqlite3.Connection, ids: Sequence[int], now: datetime) -> list[Outcome]:
    """Move tasks to the bin, all or none; a task already there keeps its first time.

    A done task stays done. Nothing is erased.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks to move. A repeated ID counts once.
        now: The removal time. Must be timezone-aware.

    Returns:
        One outcome per distinct ID, in the order first given.

    Raises:
        ValueError: If ``now`` is not timezone-aware.
        UnknownTaskError: If any ID has no task. Nothing is changed.
    """
    epoch = to_epoch(now, "now")
    with transaction(connection):
        when = from_epoch(epoch)
        return [
            _stamp(
                connection, task, _SET_REMOVED, epoch, task.is_removed, replace(task, removed=when)
            )
            for task in load_tasks(connection, ids)
        ]


def restore(connection: sqlite3.Connection, ids: Sequence[int]) -> list[Outcome]:
    """Take tasks out of the bin, all or none; a task not in the bin is left alone.

    Only the removal is undone: a task that was done stays done.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks to take out. A repeated ID counts once.

    Returns:
        One outcome per distinct ID, in the order first given.

    Raises:
        UnknownTaskError: If any ID has no task. Nothing is changed.
    """
    outcomes = []
    with transaction(connection):
        for task in load_tasks(connection, ids):
            if task.is_removed:
                connection.execute(_SET_REMOVED, (None, task.id))
                outcomes.append(Outcome(replace(task, removed=None), True))
            else:
                outcomes.append(Outcome(task, False))
    return outcomes


def undo_done(connection: sqlite3.Connection, ids: Sequence[int]) -> list[Outcome]:
    """Put done tasks back on the active list, all or none; a task not done is left alone.

    Only the completion is undone: priority, due time and creation time stay as they were.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks. A repeated ID counts once.

    Returns:
        One outcome per distinct ID, in the order first given.

    Raises:
        UnknownTaskError: If any ID has no task. Nothing is changed.
        TaskInBinError: If any task is in the bin. Nothing is changed.
    """
    outcomes = []
    with transaction(connection):
        tasks = load_tasks(connection, ids)
        check_none_in_bin(tasks)
        for task in tasks:
            if task.is_done:
                connection.execute(_SET_COMPLETED, (None, task.id))
                outcomes.append(Outcome(replace(task, completed=None), True))
            else:
                outcomes.append(Outcome(task, False))
    return outcomes


def _stamp(
    connection: sqlite3.Connection,
    task: Task,
    statement: str,
    epoch: int,
    already: bool,
    stamped: Task,
) -> Outcome:
    """Record a completion or removal time, unless the task already has one.

    Args:
        connection: The connection of the running transaction.
        task: The task, as just read inside that transaction.
        statement: The ``UPDATE`` that records the time for ``task.id``.
        epoch: The time to record, in seconds since 1970 UTC.
        already: Whether the task already has that time.
        stamped: The task as it will be after the update.
    """
    if already:
        return Outcome(task, False)
    connection.execute(statement, (epoch, task.id))
    return Outcome(stamped, True)
