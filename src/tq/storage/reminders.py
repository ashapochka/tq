"""Persistence layer: claiming the tasks that have come due, so each is reminded once.

The check runs at every shell prompt, so it opens the database its own way: it
creates nothing, never migrates, and takes the write lock only when something is due.

It also clears the mark of a rescheduled task (``clear_reminded``), on the caller's
connection and inside its transaction, so every write of ``announced_utc`` stays in this
module (ADR-14).
"""

import sqlite3
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from tq.domain.settings import Settings
from tq.domain.task import Task
from tq.storage.connection import open_existing_connection, transaction
from tq.storage.epoch import to_epoch
from tq.storage.failures import reported_as_tq_errors
from tq.storage.rows import COLUMNS, task_from_row
from tq.storage.schema import SCHEMA_VERSION, newer_version_error

# One predicate serves both the read-only check and the claim.
_DUE = (
    "completed_utc IS NULL AND removed_utc IS NULL "
    "AND due_utc IS NOT NULL AND due_utc <= ? AND announced_utc IS NULL"
)


def claim_due_tasks(db_path: Path, now: datetime, settings: Settings) -> list[Task]:
    """Mark the tasks that have come due and were not reminded, and return them.

    Args:
        db_path: The task database file. Nothing is created when it is missing. It comes
            from ``database_location``, which has already refused a data folder this user
            may not open; the ``db_path.exists()`` below relies on that.
        now: The moment of the check. Must be timezone-aware; stored as whole UTC seconds.
        settings: The reminder busy timeout and the command name (for error messages).

    Returns:
        The claimed tasks, earliest due time first, then lowest ID; an empty list when the
        file is missing, its schema version is older than ``SCHEMA_VERSION``, or nothing
        is due.

    Raises:
        DatabaseBusyError: If another program keeps the database locked for longer than
            ``settings.reminder_busy_timeout_seconds``. Nothing is changed. Its message
            names the ordinary busy timeout, not the shorter reminder wait; the service
            turns it into an empty list.
        DatabaseVersionError: If the database was made by a newer tq. Nothing is changed.
        NotADatabaseError, DatabaseFailedError, DataNotWritableError, DatabaseDamagedError,
            DatabaseIsAFolderError: as ``TaskStore``.
    """
    if not db_path.exists():
        return []
    moment = to_epoch(now, "now")
    with reported_as_tq_errors(db_path, settings):
        connection = open_existing_connection(db_path, settings.reminder_busy_timeout_seconds)
        try:
            return _claim(connection, db_path, moment, settings.command)
        finally:
            connection.close()


def _claim(connection: sqlite3.Connection, database: Path, moment: int, program: str) -> list[Task]:
    """Claim the due tasks on an open connection, taking the write lock only if needed."""
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if version > SCHEMA_VERSION:
        raise newer_version_error(database, version, program)
    if version != SCHEMA_VERSION:
        return []
    # Read first: with nothing due, no write lock is asked for.
    check = f"SELECT 1 FROM tasks WHERE {_DUE} LIMIT 1"
    if connection.execute(check, (moment,)).fetchone() is None:
        return []
    with transaction(connection):
        # Select again under the lock: another program may have claimed them meanwhile.
        select = f"SELECT {COLUMNS} FROM tasks WHERE {_DUE} ORDER BY due_utc, id"
        tasks = [task_from_row(row) for row in connection.execute(select, (moment,)).fetchall()]
        connection.execute(f"UPDATE tasks SET announced_utc = ? WHERE {_DUE}", (moment, moment))
    return tasks


def clear_reminded(connection: sqlite3.Connection, ids: Sequence[int]) -> None:
    """Clear the reminded mark of tasks, so that ``watch`` reminds them again.

    Runs on the caller's connection, inside the caller's transaction; commits nothing.

    Args:
        connection: A connection from ``open_connection``, in a transaction.
        ids: The IDs of the tasks. An unknown ID changes nothing.
    """
    for task_id in ids:
        connection.execute("UPDATE tasks SET announced_utc = NULL WHERE id = ?", (task_id,))
