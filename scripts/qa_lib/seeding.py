"""Fill a sandbox database for ``@db tasks N`` and ``@db damaged``."""

from __future__ import annotations

import sqlite3
import subprocess
from pathlib import Path

from qa_lib.locations import SandboxError

SETUP_TIMEOUT = 60.0


def _add_first_task(tq: Path, env: dict[str, str]) -> None:
    """Make the database with the installed ``tq``: it gets one task, titled ``task 1``.

    Raises:
        SandboxError: If ``tq`` fails, quoting the last line of its standard error, or runs
            longer than ``SETUP_TIMEOUT`` seconds.
    """
    try:
        done = subprocess.run(
            [str(tq), "add", "task", "1"],
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=SETUP_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        message = f"@db set-up: tq add task 1 timed out after {SETUP_TIMEOUT:g}s"
        raise SandboxError(message) from None
    if done.returncode != 0:
        reason = (done.stderr.strip().splitlines() or [""])[-1]
        message = f"@db set-up: tq add task 1 failed with exit status {done.returncode}: {reason}"
        raise SandboxError(message)


def make_tasks(db: Path, tq: Path, env: dict[str, str], count: int) -> None:
    """Leave ``count`` active tasks, ``task 1`` to ``task <count>``, in the database at ``db``.

    ``tq`` adds the first one; the rest are copies of its row with a new id and title, so the
    runner does not restate the schema.
    """
    _add_first_task(tq, env)
    connection = sqlite3.connect(db)
    try:
        columns = [row[1] for row in connection.execute("PRAGMA table_info(tasks)")]
        (first,) = connection.execute("SELECT * FROM tasks").fetchall()
        rows = []
        for number in range(2, count + 1):
            row = list(first)
            row[columns.index("id")] = number
            row[columns.index("title")] = f"task {number}"
            rows.append(row)
        marks = ", ".join("?" * len(columns))
        with connection:
            connection.executemany(f"INSERT INTO tasks VALUES ({marks})", rows)
    finally:
        connection.close()


def damage(db: Path, tq: Path, env: dict[str, str]) -> None:
    """Make the database with one task, then overwrite the tasks table's first page with ``0xFF``.

    The page of the table itself is the one to spoil: the file's last page may hold only an index.
    """
    _add_first_task(tq, env)
    connection = sqlite3.connect(db)
    try:
        page_size = connection.execute("PRAGMA page_size").fetchone()[0]
        root = connection.execute("SELECT rootpage FROM sqlite_master WHERE name = 'tasks'")
        (page,) = root.fetchone()
    finally:
        connection.close()
    with db.open("r+b") as file:
        file.seek((page - 1) * page_size)
        file.write(b"\xff" * page_size)
