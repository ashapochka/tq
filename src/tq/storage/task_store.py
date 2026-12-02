"""Persistence layer: the SQLite-backed store of tasks.

Every change is one transaction (see ``tq.storage.connection``), so a crash or
interrupt leaves either the whole change or none of it. The file must be on the
Linux filesystem (see ``tq.storage.paths``); the schema and its upgrades are in
``tq.storage.schema``; the state changes (done, removed, restored) are in
``tq.storage.task_changes``.
"""

from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from tq.domain.priority import DEFAULT_PRIORITY, Priority
from tq.domain.settings import Settings
from tq.domain.task import Task
from tq.storage.connection import (
    enable_write_ahead_log,
    open_connection,
    read_transaction,
    transaction,
)
from tq.storage.epoch import from_epoch, to_epoch
from tq.storage.failures import reported_as_tq_errors
from tq.storage.rows import COLUMNS, load_tasks, task_from_row
from tq.storage.schema import ensure_schema
from tq.storage.task_changes import TaskChanges


class TaskStore:
    """The collection of stored tasks, kept in one SQLite database file.

    A store owns one database connection for its whole life. Create it, use it,
    then call ``close``. Several stores (in this or other processes) may use
    the same file at the same time; writes take turns.

    The first time a store opens a file that does not exist yet, it creates the
    file and the schema. Its ``changes`` attribute makes the state changes of
    tasks; it is valid while the store is open.
    """

    def __init__(self, db_path: Path, settings: Settings) -> None:
        """Open the database, creating the file and the schema if they are missing.

        Args:
            db_path: The database file. Its folder must already exist.
            settings: The configured busy timeout and command name.

        Raises:
            DataNotWritableError: If this user may not write the data. Nothing is changed.
            NotADatabaseError: If the file is not a tq database. Nothing is changed.
            DatabaseBusyError: If another program keeps it locked. Nothing is changed.
            DatabaseFailedError: If the file cannot be read or written. Nothing is changed.
            DatabaseDamagedError: If the file is a database whose content is damaged.
            DatabaseIsAFolderError: If a folder stands where the file should be.
            DatabaseVersionError: If the file was written by a newer tq. Nothing is changed.
        """
        self._db_path = db_path
        self._settings = settings
        with reported_as_tq_errors(db_path, settings):
            self._connection = open_connection(db_path, settings.busy_timeout_seconds)
            try:
                ensure_schema(self._connection, db_path, settings.command)
                enable_write_ahead_log(self._connection, settings.busy_timeout_seconds)
            except BaseException:
                # A store that failed to open is never returned, so nobody could
                # close its connection: close it here before the error moves on.
                self._connection.close()
                raise
        self.changes = TaskChanges(self._connection, db_path, settings)

    def add(
        self,
        title: str,
        due: datetime | None,
        now: datetime,
        priority: Priority = DEFAULT_PRIORITY,
    ) -> Task:
        """Store a new task as a single all-or-nothing transaction.

        Args:
            title: The task title. Must already be validated: the database also
                refuses an empty one.
            due: When the task is due, or ``None``. Must be timezone-aware.
            now: The creation time. Must be timezone-aware. Stored with
                one-second precision.
            priority: How important the task is. Medium unless given.

        Returns:
            The task as stored, with its newly assigned ID. Its times have
            one-second precision and are in UTC.

        Raises:
            ValueError: If ``due`` or ``now`` is not timezone-aware.
            DataNotWritableError: If this user may not write the data. Nothing is changed.
            NotADatabaseError: If the file is not a tq database. Nothing is changed.
            DatabaseBusyError: If another program keeps it locked. Nothing is changed.
            DatabaseFailedError: If the file cannot be read or written. Nothing is changed.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            due_epoch = None if due is None else to_epoch(due, "due")
            created_epoch = to_epoch(now, "now")
            with transaction(self._connection):
                cursor = self._connection.execute(
                    "INSERT INTO tasks (title, due_utc, created_utc, priority) VALUES (?, ?, ?, ?)",
                    (title, due_epoch, created_epoch, int(priority)),
                )
            assert cursor.lastrowid is not None
            return Task(
                id=cursor.lastrowid,
                title=title,
                due=None if due_epoch is None else from_epoch(due_epoch),
                created=from_epoch(created_epoch),
                priority=priority,
            )

    def all_tasks(self) -> list[Task]:
        """Read every stored task, whether active, done or in the bin, lowest ID first.

        This is a single read, so the result is a consistent snapshot even while
        another program is adding tasks. Nothing is changed.

        Returns:
            Every task, as ``add`` would have returned it: times are
            timezone-aware UTC datetimes. An empty list if nothing is stored.

        Raises:
            DataNotWritableError: If this user may not write the data. Nothing is changed.
            NotADatabaseError: If the file is not a tq database. Nothing is changed.
            DatabaseBusyError: If another program keeps it locked. Nothing is changed.
            DatabaseFailedError: If the file cannot be read or written. Nothing is changed.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            rows = self._connection.execute(f"SELECT {COLUMNS} FROM tasks ORDER BY id").fetchall()
            return [task_from_row(row) for row in rows]

    def find(self, ids: Sequence[int]) -> list[Task]:
        """Read the named tasks, in any state, from one snapshot. Nothing is changed.

        The read does not take the write lock, so another program's write does not hold it up.

        Args:
            ids: The IDs wanted. An ID given twice counts once.

        Returns:
            The tasks, in the order each ID first appears.

        Raises:
            UnknownTaskError: If any ID has no task.
            DataNotWritableError: If this user may not write the data.
            NotADatabaseError: If the file is not a tq database.
            DatabaseBusyError: If the database stays locked past the busy timeout, which a
                read in write-ahead-log mode meets only in rare cases such as a recovery.
            DatabaseFailedError: If the file cannot be read.
        """
        with (
            reported_as_tq_errors(self._db_path, self._settings),
            read_transaction(self._connection),
        ):
            return load_tasks(self._connection, ids)

    def close(self) -> None:
        """Close the database connection. The store cannot be used afterwards."""
        self._connection.close()
