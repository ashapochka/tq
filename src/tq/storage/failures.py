"""Persistence layer: storage failures turned into errors the user can act on.

``sqlite3`` and the file system report failures as their own exception types,
which no layer above storage may name (ADR-04). So storage turns the failures it
can recognize into ``TqError`` subclasses with a one-line message that names the
file or folder and says what to do (ADR-16). Anything it cannot name is left
alone, so a real bug still shows as one, not as a vague message.

Conditions are recognized by SQLite's result code (``primary_code``), never by its
message text, which may change between versions (ADR-16).
"""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from tq.domain.errors import TqError
from tq.domain.settings import Settings

_LOCKED = frozenset({sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED})
"""Result codes for a refusal because another connection holds a lock."""

_FAILED_FILE = frozenset({sqlite3.SQLITE_IOERR, sqlite3.SQLITE_FULL, sqlite3.SQLITE_CANTOPEN})
"""Result codes for a file SQLite could not open, read or write.

``_recognized`` checks a folder in place of the file and the no-permission open failures
first, and damaged content (``SQLITE_CORRUPT``) as its own condition.
"""


class DataNotWritableError(TqError):
    """The task data's folder or files may not be written by this user."""

    def __init__(self, folder: Path) -> None:
        """Build the message from the data folder."""
        super().__init__(
            f"Cannot write the task data in {folder}: check that you may write to that "
            "folder and the files in it."
        )


class DataFolderNotCreatedError(TqError):
    """The data folder does not exist and cannot be created."""

    def __init__(self, folder: Path, reason: str) -> None:
        """Build the message from the folder and the reason the system gave."""
        super().__init__(
            f"Cannot create the data location {folder}: {reason}. Create it yourself or set "
            "XDG_DATA_HOME to a folder you own."
        )


class NotADatabaseError(TqError):
    """The database file exists but is not an SQLite database."""

    def __init__(self, database: Path, program: str) -> None:
        """Build the message from the database file and the configured program name."""
        super().__init__(
            f"{database} is not a {program} task database. It has not been changed; move it "
            "aside to start a new one."
        )


class DatabaseDamagedError(TqError):
    """The database file is an SQLite database whose content is damaged."""

    def __init__(self, database: Path, detail: str) -> None:
        """Build the message from the database file and SQLite's description."""
        super().__init__(
            f"The task database {database} is damaged: {detail}. It has not been changed. "
            "SQLite's .recover command may save its tasks; otherwise restore it from a "
            "backup or move it aside to start a new one."
        )


class DatabaseIsAFolderError(TqError):
    """A folder stands where the database file should be."""

    def __init__(self, database: Path, program: str) -> None:
        """Build the message from the path and the configured program name."""
        super().__init__(
            f"{database} is a folder, not a {program} task database. It has not been "
            "changed; move it aside to start a new one."
        )


class DataFolderNotOpenedError(TqError):
    """The data folder exists, but this user may not open (search) it."""

    def __init__(self, folder: Path) -> None:
        """Build the message from the data folder."""
        super().__init__(
            f"Cannot open the data location {folder}: permission denied. Check that you may "
            "open that folder and read and write the files in it."
        )


class DatabaseBusyError(TqError):
    """Another program kept the database locked for longer than the busy timeout."""

    def __init__(self, database: Path, busy_timeout_seconds: float) -> None:
        """Build the message from the database file and the configured timeout."""
        super().__init__(
            f"The task database {database} is busy: another program has been writing to "
            f"it for more than {busy_timeout_seconds:g} seconds. Try again."
        )


class DatabaseFailedError(TqError):
    """The file could not be opened, read or written.

    Causes: an input/output failure, a full disk, or another file SQLite cannot open.
    """

    def __init__(self, database: Path, detail: str) -> None:
        """Build the message from the database file and SQLite's description."""
        super().__init__(
            f"The task database {database} could not be used: {detail}. Check the file and "
            "the disk it is on, then try again."
        )


def _may_write(database: Path) -> bool:
    """Tell whether this user may write the database file, or create it in its folder."""
    if os.path.exists(database):
        return os.access(database, os.R_OK | os.W_OK)
    return os.access(database.parent, os.W_OK | os.X_OK)


def primary_code(error: sqlite3.Error) -> int | None:
    """Return SQLite's primary result code for the failure, or None if it carries none.

    An extended code, such as ``SQLITE_READONLY_DIRECTORY``, keeps its primary code in its
    low 8 bits. An error that Python's ``sqlite3`` module raises itself (such as using a
    closed connection) has no code.
    """
    code: int | None = getattr(error, "sqlite_errorcode", None)
    return None if code is None else code & 0xFF


def is_locked(error: sqlite3.Error) -> bool:
    """Tell whether SQLite refused because another connection holds a lock."""
    return primary_code(error) in _LOCKED


def _recognized(error: sqlite3.Error, database: Path, settings: Settings) -> TqError | None:
    """Return the user error for a failure storage can name, or None to leave it alone."""
    code = primary_code(error)
    if code == sqlite3.SQLITE_CANTOPEN and os.path.isdir(database):
        return DatabaseIsAFolderError(database, settings.command)
    if code == sqlite3.SQLITE_CANTOPEN and not os.access(database.parent, os.X_OK):
        return DataFolderNotOpenedError(database.parent)
    if code == sqlite3.SQLITE_READONLY or (
        code == sqlite3.SQLITE_CANTOPEN and not _may_write(database)
    ):
        return DataNotWritableError(database.parent)
    if code == sqlite3.SQLITE_NOTADB:
        return NotADatabaseError(database, settings.command)
    if code == sqlite3.SQLITE_CORRUPT:
        return DatabaseDamagedError(database, str(error))
    if is_locked(error):
        return DatabaseBusyError(database, settings.busy_timeout_seconds)
    if code in _FAILED_FILE:
        return DatabaseFailedError(database, str(error))
    return None


@contextmanager
def reported_as_tq_errors(database: Path, settings: Settings) -> Iterator[None]:
    """Run the body, turning the storage failures it can name into ``TqError``.

    Args:
        database: The database file the body works on; named in the messages.
        settings: The configured command name and busy timeout, named in the messages.

    Raises:
        DataFolderNotOpenedError: The database's folder cannot be searched.
        DataNotWritableError: The folder or a file in it may not be written.
        NotADatabaseError: The file is not an SQLite database.
        DatabaseDamagedError: The file is a database whose content is damaged.
        DatabaseIsAFolderError: A folder stands where the file should be.
        DatabaseBusyError: The database stayed locked past the busy timeout.
        DatabaseFailedError: The file could not be opened, read or written.
        Any other exception raised by the body, unchanged: an error storage cannot
            name is a bug in tq and must show as one (ADR-16 rule 3).
    """
    try:
        yield
    except sqlite3.Error as error:
        user_error = _recognized(error, database, settings)
        if user_error is None:
            raise
        raise user_error from error
