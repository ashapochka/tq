"""Persistence layer: storage failures turned into errors the user can act on.

``sqlite3`` and the file system report failures as their own exception types,
which no layer above storage may name (ADR-04). So storage turns the failures it
can recognize into ``TqError`` subclasses with a one-line message that names the
file or folder and says what to do (ADR-16). Anything it cannot name is left
alone, so a real bug still shows as one, not as a vague message.

Python 3.10 has no SQLite error codes on exceptions, so conditions are recognized
from SQLite's message text, as ``connection`` already does for "locked".
"""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from tq.domain.errors import TqError
from tq.domain.settings import Settings

_FAILED_INPUT_OUTPUT = ("disk i/o error", "unable to open", "disk is full", "malformed")
"""SQLite's words for a file it could not read or write; other errors are bugs in tq."""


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
            f"Cannot create the data folder {folder}: {reason}. Create it yourself or set "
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


class DatabaseBusyError(TqError):
    """Another program kept the database locked for longer than the busy timeout."""

    def __init__(self, database: Path, busy_timeout_seconds: float) -> None:
        """Build the message from the database file and the configured timeout."""
        super().__init__(
            f"The task database {database} is busy: another program has been writing to "
            f"it for more than {busy_timeout_seconds:g} seconds. Try again."
        )


class DatabaseFailedError(TqError):
    """The file could not be read or written (input/output failure, full disk, damage)."""

    def __init__(self, database: Path, detail: str) -> None:
        """Build the message from the database file and SQLite's description."""
        super().__init__(
            f"The task database {database} could not be used: {detail}. Check the file and "
            "the disk it is on, then try again."
        )


def _may_write(database: Path) -> bool:
    """Tell whether this user may write the database file, or create it in its folder."""
    if database.exists():
        return os.access(database, os.R_OK | os.W_OK)
    return os.access(database.parent, os.W_OK | os.X_OK)


def _recognized(error: sqlite3.Error, database: Path, settings: Settings) -> TqError | None:
    """Return the user error for a failure storage can name, or None to leave it alone."""
    text = str(error).lower()
    if "readonly" in text or ("unable to open" in text and not _may_write(database)):
        return DataNotWritableError(database.parent)
    if isinstance(error, sqlite3.DatabaseError) and "not a database" in text:
        return NotADatabaseError(database, settings.command)
    if isinstance(error, sqlite3.OperationalError) and ("locked" in text or "busy" in text):
        return DatabaseBusyError(database, settings.busy_timeout_seconds)
    if isinstance(error, sqlite3.OperationalError) and any(
        condition in text for condition in _FAILED_INPUT_OUTPUT
    ):
        return DatabaseFailedError(database, str(error))
    return None


@contextmanager
def reported_as_tq_errors(database: Path, settings: Settings) -> Iterator[None]:
    """Run the body, turning the storage failures it can name into ``TqError``.

    Args:
        database: The database file the body works on; named in the messages.
        settings: The configured command name and busy timeout, named in the messages.

    Raises:
        DataNotWritableError: The folder or a file in it may not be written.
        NotADatabaseError: The file is not an SQLite database.
        DatabaseBusyError: The database stayed locked past the busy timeout.
        DatabaseFailedError: The file could not be read or written.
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
