"""Tests of the QA library's builders of databases as earlier versions of tq made them."""

import sqlite3
from pathlib import Path

from qa_lib.old_database import (
    EARLIER_TITLES,
    build_version_1_database,
    build_version_2_database,
)


def _columns(db_path: Path) -> list[str]:
    connection = sqlite3.connect(db_path)
    try:
        return [row[1] for row in connection.execute("PRAGMA table_info(tasks)")]
    finally:
        connection.close()


def _user_version(db_path: Path) -> int:
    connection = sqlite3.connect(db_path)
    try:
        return int(connection.execute("PRAGMA user_version").fetchone()[0])
    finally:
        connection.close()


def test_version_2_has_the_priority_column_and_nothing_newer(tmp_path: Path) -> None:
    db_path = tmp_path / "tq.db"
    build_version_2_database(db_path)
    assert _user_version(db_path) == 2
    assert _columns(db_path) == [
        "id",
        "title",
        "due_utc",
        "created_utc",
        "announced_utc",
        "priority",
    ]


def test_version_2_holds_the_two_earlier_tasks_at_medium_priority(tmp_path: Path) -> None:
    db_path = tmp_path / "tq.db"
    build_version_2_database(db_path)
    connection = sqlite3.connect(db_path)
    try:
        rows = connection.execute("SELECT title, priority FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()
    assert rows == [(title, 2) for title in EARLIER_TITLES]


def test_version_1_still_has_no_priority_column(tmp_path: Path) -> None:
    db_path = tmp_path / "tq.db"
    build_version_1_database(db_path)
    assert "priority" not in _columns(db_path)
    assert _user_version(db_path) == 1
