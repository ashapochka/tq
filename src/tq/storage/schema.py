"""The database schema: its version, the first-run tables and the upgrade steps."""

import sqlite3
from pathlib import Path

from tq.domain.errors import TqError
from tq.storage.connection import transaction

SCHEMA_VERSION = 3
"""Value of ``PRAGMA user_version`` for the schema this code creates and understands."""

# AUTOINCREMENT matters: without it SQLite may reuse the ID of the most recently
# deleted row. The title check trims all ASCII whitespace, not only spaces.
# announced_utc is set when a reminder is shown (tq.storage.reminders); NULL means not reminded yet.
# priority is 1 (high), 2 (medium) or 3 (low), so ascending order is most urgent first.
# completed_utc and removed_utc are independent: a task can be done, in the bin, or both.
_PRIORITY_COLUMN = "priority INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 3)"
_CREATE_TASKS_TABLE = f"""
CREATE TABLE tasks (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    title         TEXT    NOT NULL CHECK (length(trim(title, char(32, 9, 10, 11, 12, 13))) > 0),
    due_utc       INTEGER,
    created_utc   INTEGER NOT NULL,
    announced_utc INTEGER,
    {_PRIORITY_COLUMN},
    completed_utc INTEGER,
    removed_utc   INTEGER
)
"""

# Upgrade steps in order: _MIGRATIONS[0] takes a version 1 database to version 2,
# _MIGRATIONS[1] takes version 2 to 3, and so on. A step is a tuple of statements.
# A step may only add to the schema; it runs inside the same transaction as the
# version bump.
_MIGRATIONS = (
    (f"ALTER TABLE tasks ADD COLUMN {_PRIORITY_COLUMN}",),
    (
        "ALTER TABLE tasks ADD COLUMN completed_utc INTEGER",
        "ALTER TABLE tasks ADD COLUMN removed_utc INTEGER",
    ),
)


class DatabaseVersionError(TqError):
    """The database was made by a newer version of tq than this one."""


def newer_version_error(database: Path, version: int, program: str) -> DatabaseVersionError:
    """Build the refusal for a database whose schema is newer than this tq understands.

    Args:
        database: The database file, named in the message.
        version: The schema version found in the file.
        program: The configured program name, used in the message.

    Returns:
        The error to raise; every command and the reminder check share its message.
    """
    return DatabaseVersionError(
        f"The task database {database} was made by a newer version of {program} "
        f"(schema {version}; this version understands up to {SCHEMA_VERSION}). "
        "Upgrade this program instead of using the file."
    )


def _checked_version(connection: sqlite3.Connection, database: Path, program: str) -> int:
    """Read the schema version, refusing a newer one.

    Args:
        connection: A connection from ``open_connection``.
        database: The database file, named in the message of a refusal.
        program: The configured program name, used in the message of a refusal.

    Returns:
        The schema version stored in the file.

    Raises:
        DatabaseVersionError: If the file was made by a newer tq.
    """
    version: int = connection.execute("PRAGMA user_version").fetchone()[0]
    if version > SCHEMA_VERSION:
        raise newer_version_error(database, version, program)
    return version


def ensure_schema(connection: sqlite3.Connection, database: Path, program: str) -> None:
    """Create the tables on a new file, or upgrade an older file, safely if programs race.

    Reads the schema version without a lock and returns at once when it is
    current, so a reader never waits for a writer. Only to create or upgrade
    it takes the write lock, and reads the version again under it: when
    several programs open the same old database at once, the first upgrades
    it and the others find nothing left to do.

    Args:
        connection: A connection from ``open_connection``.
        database: The database file, named in the message of a refusal.
        program: The configured program name, used in the message of a refusal.

    Raises:
        DatabaseVersionError: If the file was made by a newer tq.
    """
    if _checked_version(connection, database, program) == SCHEMA_VERSION:
        return
    with transaction(connection):
        version = _checked_version(connection, database, program)
        if version == 0:
            connection.execute(_CREATE_TASKS_TABLE)
        else:
            for step in _MIGRATIONS[version - 1 :]:
                for statement in step:
                    connection.execute(statement)
        # Written even if another program upgraded first (the loop is then empty):
        # a branch only a race could reach would break the coverage floor.
        connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
