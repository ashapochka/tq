"""Reading task rows from the database and turning them into ``Task`` values."""

import sqlite3
from collections.abc import Sequence

from tq.domain.errors import UnknownTaskError
from tq.domain.priority import Priority
from tq.domain.task import Task
from tq.storage.epoch import from_epoch

COLUMNS = "id, title, due_utc, created_utc, priority, completed_utc, removed_utc"
"""The columns every task query selects, in the order ``task_from_row`` expects."""

MAX_STORABLE_ID = 2**63 - 1
"""The largest task ID SQLite can store: a larger ID never names a task."""

QUERY_CHUNK = 500
"""IDs asked for in one query: below the 999-value limit of older SQLite versions."""


def task_from_row(
    row: tuple[int, str, int | None, int, int, int | None, int | None],
) -> Task:
    """Build a task from a row selected with ``COLUMNS``."""
    task_id, title, due, created, priority, completed, removed = row
    return Task(
        id=task_id,
        title=title,
        due=None if due is None else from_epoch(due),
        created=from_epoch(created),
        priority=Priority(priority),
        completed=None if completed is None else from_epoch(completed),
        removed=None if removed is None else from_epoch(removed),
    )


def load_tasks(connection: sqlite3.Connection, ids: Sequence[int]) -> list[Task]:
    """Read the named tasks in the order given, each once; refuse if any is missing.

    Call it inside a transaction, so the answer cannot change before the caller
    acts on it.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs wanted. A repeated ID counts once.

    Returns:
        The tasks, in the order each ID first appears.

    Raises:
        UnknownTaskError: If any ID has no task.
    """
    wanted = list(dict.fromkeys(ids))
    # An ID above SQLite's largest integer cannot name a task; asking for it would
    # fail, so it is simply not asked for and is reported missing below.
    storable = [task_id for task_id in wanted if task_id <= MAX_STORABLE_ID]
    found: dict[int, Task] = {}
    for start in range(0, len(storable), QUERY_CHUNK):
        chunk = storable[start : start + QUERY_CHUNK]
        marks = ", ".join("?" * len(chunk))
        rows = connection.execute(f"SELECT {COLUMNS} FROM tasks WHERE id IN ({marks})", chunk)
        found.update((task.id, task) for task in map(task_from_row, rows.fetchall()))
    missing = [task_id for task_id in wanted if task_id not in found]
    if missing:
        raise UnknownTaskError(missing)
    return [found[task_id] for task_id in wanted]
