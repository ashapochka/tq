"""Erasing tasks from the bin for good: the only place that deletes rows (ADR-24)."""

import sqlite3
from collections.abc import Sequence

from tq.domain.state_rules import check_all_in_bin
from tq.domain.task import Task
from tq.storage.connection import read_transaction, transaction
from tq.storage.rows import load_tasks


def bin_tasks(connection: sqlite3.Connection, ids: Sequence[int]) -> list[Task]:
    """Read the named tasks and check that every one is in the bin. Nothing is changed.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks. A repeated ID counts once.

    Returns:
        The tasks, in the order each ID first appears.

    Raises:
        UnknownTaskError: If any ID has no task.
        TaskNotInBinError: If any task is not in the bin.
    """
    with read_transaction(connection):
        tasks = load_tasks(connection, ids)
        check_all_in_bin(tasks)
        return tasks


def purge(connection: sqlite3.Connection, ids: Sequence[int]) -> list[Task]:
    """Erase the named tasks for good, all or none; every one must still be in the bin.

    IDs stay used: ``AUTOINCREMENT`` never gives them again. The rows are deleted plainly;
    the file is not scrubbed (ADR-24 rule 9).

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks. A repeated ID counts once.

    Returns:
        The erased tasks, as they were, in the order each ID first appears.

    Raises:
        UnknownTaskError: If any ID has no task. Nothing is erased.
        TaskNotInBinError: If any task is not in the bin. Nothing is erased.
    """
    with transaction(connection):
        tasks = load_tasks(connection, ids)
        check_all_in_bin(tasks)
        connection.executemany("DELETE FROM tasks WHERE id = ?", [(task.id,) for task in tasks])
        return tasks
