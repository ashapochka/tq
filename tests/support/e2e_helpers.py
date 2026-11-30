"""Helpers for the end-to-end tests: the stored database and processes started at once."""

import sqlite3
import subprocess
from pathlib import Path

from support.configuration import configured_settings


def database_path(data_home: Path) -> Path:
    """The database file ``tq`` uses under ``data_home``, from the configured settings."""
    settings = configured_settings()
    return data_home / settings.data_directory / settings.database_file


def stored_tasks(data_home: Path) -> list[sqlite3.Row]:
    """Every stored task, by ID; fails naming the path when there is no database file."""
    path = database_path(data_home)
    assert path.exists(), f"no database file at {path}"
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


def schema_version(data_home: Path) -> int:
    """The schema version (``user_version``) of the stored database; fails naming a missing file."""
    path = database_path(data_home)
    assert path.exists(), f"no database file at {path}"
    connection = sqlite3.connect(path)
    try:
        return int(connection.execute("PRAGMA user_version").fetchone()[0])
    finally:
        connection.close()


def start_tq(tq_executable: Path, tq_env: dict[str, str], *args: str) -> "subprocess.Popen[str]":
    """Start ``tq`` without waiting, with its output on pipes (read with ``communicate``)."""
    return subprocess.Popen(
        [str(tq_executable), *args],
        env=tq_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
