"""Giving stored tasks a new due time, or none."""

import sqlite3
from collections.abc import Sequence
from dataclasses import replace
from datetime import datetime

from tq.domain.state_rules import check_none_done, check_none_in_bin
from tq.domain.task import Task
from tq.storage.connection import transaction
from tq.storage.epoch import from_epoch, to_epoch
from tq.storage.reminders import clear_reminded
from tq.storage.rows import load_tasks


def reschedule(
    connection: sqlite3.Connection, ids: Sequence[int], due: datetime | None
) -> list[Task]:
    """Give tasks a new due time, or none, all or none; clear their reminded mark.

    Clearing the mark makes ``watch`` remind the task again at its new time.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks. A repeated ID counts once.
        due: The new due time (timezone-aware), or ``None`` to remove it.

    Returns:
        The tasks as they are afterwards, in the order each ID first appears.

    Raises:
        ValueError: If ``due`` is not timezone-aware.
        UnknownTaskError: If any ID has no task. Nothing is changed.
        TaskInBinError: If any task is in the bin. Nothing is changed.
        TaskDoneError: If any task is done. Nothing is changed.
    """
    epoch = None if due is None else to_epoch(due, "due")
    new_due = None if epoch is None else from_epoch(epoch)
    with transaction(connection):
        tasks = load_tasks(connection, ids)
        check_none_in_bin(tasks)
        check_none_done(tasks)
        for task in tasks:
            connection.execute(
                "UPDATE tasks SET due_utc = ? WHERE id = ?",
                (epoch, task.id),
            )
        clear_reminded(connection, [task.id for task in tasks])
        return [replace(task, due=new_due) for task in tasks]
