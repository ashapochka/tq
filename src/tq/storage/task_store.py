"""Persistence layer: the SQLite-backed store of tasks.

Every change is one transaction (see ``tq.storage.connection``), so a crash or
interrupt leaves either the whole change or none of it. The file must be on the
Linux filesystem (see ``tq.storage.paths``); the schema and its upgrades are in
``tq.storage.schema``.
"""

from datetime import datetime, timezone
from pathlib import Path

from tq.domain.priority import DEFAULT_PRIORITY, Priority
from tq.domain.task import Task
from tq.storage.connection import open_connection, transaction
from tq.storage.schema import ensure_schema


class TaskStore:
    """The collection of stored tasks, kept in one SQLite database file.

    A store owns one database connection for its whole life. Create it, use it,
    then call ``close``. Several stores (in this or other processes) may use
    the same file at the same time; writes take turns.

    The first time a store opens a file that does not exist yet, it creates the
    file and the schema.
    """

    def __init__(self, db_path: Path) -> None:
        """Open the database, creating the file and the schema if they are missing.

        Args:
            db_path: The database file. Its folder must already exist.

        Raises:
            sqlite3.OperationalError: If the file cannot be opened, for example
                because another program holds the database locked for longer
                than ``connection.BUSY_TIMEOUT_SECONDS``.
        """
        self._connection = open_connection(db_path)
        try:
            ensure_schema(self._connection)
        except BaseException:
            # A store that failed to open is never returned, so nobody could
            # close its connection: close it here before the error moves on.
            self._connection.close()
            raise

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
            sqlite3.IntegrityError: If the database refuses the title (empty).
            sqlite3.OperationalError: If the database stayed locked by another
                program for longer than ``connection.BUSY_TIMEOUT_SECONDS``.
        """
        due_epoch = None if due is None else _to_epoch(due, "due")
        created_epoch = _to_epoch(now, "now")
        with transaction(self._connection):
            cursor = self._connection.execute(
                "INSERT INTO tasks (title, due_utc, created_utc, priority) VALUES (?, ?, ?, ?)",
                (title, due_epoch, created_epoch, int(priority)),
            )
        assert cursor.lastrowid is not None
        return Task(
            id=cursor.lastrowid,
            title=title,
            due=None if due_epoch is None else _from_epoch(due_epoch),
            created=_from_epoch(created_epoch),
            priority=priority,
        )

    def all_tasks(self) -> list[Task]:
        """Read every stored task, oldest first (lowest ID first).

        This is a single read, so the result is a consistent snapshot even while
        another program is adding tasks. Nothing is changed.

        Returns:
            Every task, as ``add`` would have returned it: times are
            timezone-aware UTC datetimes. An empty list if nothing is stored.

        Raises:
            sqlite3.OperationalError: If the database stayed locked by another
                program for longer than ``connection.BUSY_TIMEOUT_SECONDS``.
        """
        rows = self._connection.execute(
            "SELECT id, title, due_utc, created_utc, priority FROM tasks ORDER BY id"
        ).fetchall()
        return [
            Task(
                id=task_id,
                title=title,
                due=None if due_epoch is None else _from_epoch(due_epoch),
                created=_from_epoch(created_epoch),
                priority=Priority(priority),
            )
            for task_id, title, due_epoch, created_epoch, priority in rows
        ]

    def close(self) -> None:
        """Close the database connection. The store cannot be used afterwards."""
        self._connection.close()


def _to_epoch(moment: datetime, name: str) -> int:
    """Convert a timezone-aware datetime to whole seconds since 1970 UTC."""
    if moment.tzinfo is None:
        raise ValueError(f"{name} must be timezone-aware")
    return int(moment.timestamp())


def _from_epoch(seconds: int) -> datetime:
    """Convert whole seconds since 1970 UTC to a timezone-aware UTC datetime."""
    return datetime.fromtimestamp(seconds, tz=timezone.utc)
