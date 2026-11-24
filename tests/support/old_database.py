"""Test helper: build a task database exactly as the first version of tq made it.

The first version had no ``priority`` column and schema version 1. Upgrade tests
need such a file, made by hand, so they do not depend on the current code.
"""

import sqlite3
from pathlib import Path

VERSION_1_SCHEMA = """
CREATE TABLE tasks (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    title         TEXT    NOT NULL CHECK (length(trim(title, char(32, 9, 10, 11, 12, 13))) > 0),
    due_utc       INTEGER,
    created_utc   INTEGER NOT NULL,
    announced_utc INTEGER
)
"""

EARLIER_TITLES = ("earlier task one", "earlier task two")


def build_version_1_database(db_path: Path) -> None:
    """Create a version 1 database with two tasks at ``db_path``.

    Args:
        db_path: Where to create the file. Its folder is created if needed.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path, isolation_level=None)
    try:
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute(VERSION_1_SCHEMA)
        for number, title in enumerate(EARLIER_TITLES, start=1):
            connection.execute(
                "INSERT INTO tasks (title, due_utc, created_utc) VALUES (?, ?, ?)",
                (title, 1_800_000_000 + number if number == 2 else None, 1_700_000_000 + number),
            )
        connection.execute("PRAGMA user_version = 1")
    finally:
        connection.close()
