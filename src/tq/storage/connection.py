"""Opening a safe SQLite connection and running all-or-nothing write transactions.

Safety rests on SQLite's own guarantees: every change is one transaction, so a
crash or interrupt leaves either the whole change or none of it, and the
database runs in write-ahead-log mode with full synchronization so that a
committed change survives a power cut.
"""

import sqlite3
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from tq.storage.failures import is_locked

_RETRY_PAUSE_SECONDS = 0.02


def open_connection(db_path: Path, busy_timeout_seconds: float) -> sqlite3.Connection:
    """Open the database file with full synchronization, in whatever journal mode it has.

    The caller switches the file to write-ahead-log mode with ``enable_write_ahead_log``
    after it has checked the schema version: the switch needs a lock, and a newer
    database must be refused without waiting for one.

    Args:
        db_path: The database file. Its folder must already exist. The file is
            created if it is missing.
        busy_timeout_seconds: How long a write waits for another program's write
            to finish before failing.

    Returns:
        An open connection with no implicit transactions: use ``transaction``
        for every change. The caller closes it.

    SQLite's own errors (a locked, read-only or damaged file) pass through
    unchanged; ``TaskStore`` turns them into user errors with
    ``failures.reported_as_tq_errors``.
    """
    # isolation_level=None turns off Python's implicit transactions, so the
    # BEGIN and COMMIT in ``transaction`` are the only ones that happen.
    connection = sqlite3.connect(db_path, timeout=busy_timeout_seconds, isolation_level=None)
    try:
        connection.execute("PRAGMA synchronous = FULL")
    except BaseException:
        # A connection that failed to open is never returned, so nobody could
        # close it: close it here before the error moves on.
        connection.close()
        raise
    return connection


def open_existing_connection(db_path: Path, busy_timeout_seconds: float) -> sqlite3.Connection:
    """Open an existing database file for reading and writing, never creating it.

    The file is already in write-ahead-log mode, so the mode is not switched; the
    other pragmas are those of ``open_connection``.

    Args:
        db_path: The database file. SQLite refuses it when it is missing.
        busy_timeout_seconds: How long a write waits for another program's write.

    Returns:
        An open connection with no implicit transactions. The caller closes it.

    Raises:
        OperationalError: If the file is missing or cannot be opened.
        DatabaseError: If the file is not a database. The caller turns both
            into a user error; the connection is closed first.
    """
    # mode=rw (not rwc) makes SQLite refuse a missing file instead of creating it.
    connection = sqlite3.connect(
        f"{db_path.as_uri()}?mode=rw", uri=True, timeout=busy_timeout_seconds, isolation_level=None
    )
    try:
        # The pragma reads the file header, so it fails on a file that is not a database.
        connection.execute("PRAGMA synchronous = FULL")
    except BaseException:
        # A connection that failed to open is never returned, so nobody could
        # close it: close it here before the error moves on.
        connection.close()
        raise
    return connection


def enable_write_ahead_log(connection: sqlite3.Connection, busy_timeout_seconds: float) -> None:
    """Switch the database file to write-ahead-log mode, waiting if it is busy.

    The mode is stored in the file, so only the first program to open a new
    database really switches it. While it does, SQLite may refuse the same
    switch from another program at once with "database is locked", without
    waiting for the busy timeout. So retry here, for as long as a write is
    allowed to wait. The busy and locked result codes decide the retry, not
    the wording.
    """
    if connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal":
        return
    give_up_at = time.monotonic() + busy_timeout_seconds
    while True:
        try:
            connection.execute("PRAGMA journal_mode = WAL")
            return
        except sqlite3.OperationalError as error:
            if not is_locked(error) or time.monotonic() >= give_up_at:
                raise
            time.sleep(_RETRY_PAUSE_SECONDS)


@contextmanager
def transaction(connection: sqlite3.Connection) -> Iterator[None]:
    """Run the body as one write transaction: all of it is kept, or none of it.

    The write lock is taken at the start (``BEGIN IMMEDIATE``), so a program
    that has to wait does so before it does any work.

    Args:
        connection: A connection from ``open_connection``.
    """
    with _transaction(connection, "BEGIN IMMEDIATE"):
        yield


@contextmanager
def read_transaction(connection: sqlite3.Connection) -> Iterator[None]:
    """Run the body as one read: a single snapshot, without taking the write lock.

    ``BEGIN`` (deferred) starts a read transaction; in write-ahead-log mode it does not
    wait for another program's write lock and sees the data as it was before that
    program's unfinished change. Ends with ``COMMIT``, or ``ROLLBACK`` on any exception.

    Args:
        connection: A connection from ``open_connection``.
    """
    with _transaction(connection, "BEGIN"):
        yield


@contextmanager
def _transaction(connection: sqlite3.Connection, begin: str) -> Iterator[None]:
    """Begin with the ``begin`` statement, commit after the body, roll back on any exception."""
    connection.execute(begin)
    try:
        yield
        connection.execute("COMMIT")
    except BaseException:
        # BaseException on purpose: a Ctrl-C must roll back too.
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        raise
