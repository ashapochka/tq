"""Build SQLite errors that carry a result code, for failures no real run produces cheaply."""

import sqlite3

_NAMES = {
    sqlite3.SQLITE_BUSY: "SQLITE_BUSY",
    sqlite3.SQLITE_LOCKED: "SQLITE_LOCKED",
    sqlite3.SQLITE_READONLY: "SQLITE_READONLY",
    sqlite3.SQLITE_IOERR: "SQLITE_IOERR",
    sqlite3.SQLITE_FULL: "SQLITE_FULL",
    sqlite3.SQLITE_CORRUPT: "SQLITE_CORRUPT",
    sqlite3.SQLITE_CANTOPEN: "SQLITE_CANTOPEN",
    sqlite3.SQLITE_NOTADB: "SQLITE_NOTADB",
    sqlite3.SQLITE_READONLY_DIRECTORY: "SQLITE_READONLY_DIRECTORY",
}


def coded(kind: type[sqlite3.Error], message: str, code: int) -> sqlite3.Error:
    """Return an error of this kind with SQLite's result code and name set, as SQLite does."""
    error = kind(message)
    error.sqlite_errorcode = code
    error.sqlite_errorname = _NAMES.get(code, f"SQLITE_{code}")
    return error
