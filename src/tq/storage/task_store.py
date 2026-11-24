"""Persistence layer: the SQLite-backed store of tasks.

Safety rests on SQLite's own guarantees: every change is one transaction, so a
crash or interrupt leaves either the whole change or none of it, and the
database runs in write-ahead-log mode with full synchronization so that a
committed task survives a power cut. The file must be on the Linux filesystem
(see ``tq.storage.paths``).
"""

import sqlite3
import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from tq import COMMAND_NAME
from tq.domain.errors import TqError
from tq.domain.priority import DEFAULT_PRIORITY, Priority
from tq.domain.task import Task

SCHEMA_VERSION = 2
"""Value of ``PRAGMA user_version`` for the schema this code creates and understands."""

BUSY_TIMEOUT_SECONDS = 5.0
"""How long a write waits for another program's write to finish before failing."""

_RETRY_PAUSE_SECONDS = 0.02

# AUTOINCREMENT matters: without it SQLite may reuse the ID of the most recently
# deleted row. The title check trims all ASCII whitespace, not only spaces.
# announced_utc is unused for now; it is reserved for terminal notifications.
# priority is 1 (high), 2 (medium) or 3 (low), so ascending order is most urgent first.
_PRIORITY_COLUMN = "priority INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 3)"
_CREATE_TASKS_TABLE = f"""
CREATE TABLE tasks (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    title         TEXT    NOT NULL CHECK (length(trim(title, char(32, 9, 10, 11, 12, 13))) > 0),
    due_utc       INTEGER,
    created_utc   INTEGER NOT NULL,
    announced_utc INTEGER,
    {_PRIORITY_COLUMN}
)
"""

# Upgrade steps in order: _MIGRATIONS[0] takes a version 1 database to version 2,
# _MIGRATIONS[1] would take version 2 to 3, and so on. A step may only add to the
# schema; it runs inside the same transaction as the version bump.
_MIGRATIONS = (f"ALTER TABLE tasks ADD COLUMN {_PRIORITY_COLUMN}",)


class DatabaseVersionError(TqError):
    """The database was made by a newer version of tq than this one."""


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
                than ``BUSY_TIMEOUT_SECONDS``.
        """
        # isolation_level=None turns off Python's implicit transactions, so the
        # BEGIN and COMMIT in ``_transaction`` are the only ones that happen.
        self._connection = sqlite3.connect(
            db_path, timeout=BUSY_TIMEOUT_SECONDS, isolation_level=None
        )
        try:
            self._enable_write_ahead_log()
            self._connection.execute("PRAGMA synchronous = FULL")
            self._ensure_schema()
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
                program for longer than ``BUSY_TIMEOUT_SECONDS``.
        """
        due_epoch = None if due is None else _to_epoch(due, "due")
        created_epoch = _to_epoch(now, "now")
        with self._transaction():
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
                program for longer than ``BUSY_TIMEOUT_SECONDS``.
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

    def _enable_write_ahead_log(self) -> None:
        """Switch the database file to write-ahead-log mode, waiting if it is busy.

        The mode is stored in the file, so only the first program to open a new
        database really switches it. While it does, SQLite may refuse the same
        switch from another program at once with "database is locked", without
        waiting for the busy timeout. So retry here, for as long as a write is
        allowed to wait.
        """
        if self._connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal":
            return
        give_up_at = time.monotonic() + BUSY_TIMEOUT_SECONDS
        while True:
            try:
                self._connection.execute("PRAGMA journal_mode = WAL")
                return
            except sqlite3.OperationalError as error:
                if "locked" not in str(error) or time.monotonic() >= give_up_at:
                    raise
                time.sleep(_RETRY_PAUSE_SECONDS)

    def _ensure_schema(self) -> None:
        """Create the tables on a new file, or upgrade an older file, safely if programs race.

        Runs as one transaction that first reads the schema version, so when
        several programs open the same old database at once, the first upgrades
        it and the others find nothing left to do.

        Raises:
            DatabaseVersionError: If the file was made by a newer tq.
        """
        with self._transaction():
            version = self._connection.execute("PRAGMA user_version").fetchone()[0]
            if version > SCHEMA_VERSION:
                raise DatabaseVersionError(
                    f"This task database was made by a newer version of {COMMAND_NAME} "
                    f"(schema {version}; this version understands up to {SCHEMA_VERSION}). "
                    "Upgrade this program instead of using the file."
                )
            if version == 0:
                self._connection.execute(_CREATE_TASKS_TABLE)
            else:
                for step in _MIGRATIONS[version - 1 :]:
                    self._connection.execute(step)
            if version != SCHEMA_VERSION:
                self._connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    @contextmanager
    def _transaction(self) -> Iterator[None]:
        """Run the body as one write transaction: all of it is kept, or none of it.

        The write lock is taken at the start (``BEGIN IMMEDIATE``), so a program
        that has to wait does so before it does any work.
        """
        self._connection.execute("BEGIN IMMEDIATE")
        try:
            yield
            self._connection.execute("COMMIT")
        except BaseException:
            # BaseException on purpose: a Ctrl-C must roll back too.
            if self._connection.in_transaction:
                self._connection.execute("ROLLBACK")
            raise


def _to_epoch(moment: datetime, name: str) -> int:
    """Convert a timezone-aware datetime to whole seconds since 1970 UTC."""
    if moment.tzinfo is None:
        raise ValueError(f"{name} must be timezone-aware")
    return int(moment.timestamp())


def _from_epoch(seconds: int) -> datetime:
    """Convert whole seconds since 1970 UTC to a timezone-aware UTC datetime."""
    return datetime.fromtimestamp(seconds, tz=timezone.utc)
