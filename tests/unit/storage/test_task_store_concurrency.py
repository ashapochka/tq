"""Tests of the corruption guarantees, using real processes.

These are the tests that matter most for "protected from easy corruption":
two programs writing at once, and a program killed in the middle of a write.
"""

import sqlite3
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from support import crash_writer
from support.configuration import configured_settings
from tq.storage.environment import Environment
from tq.storage.paths import database_path
from tq.storage.schema import ensure_schema
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
TASKS_PER_WRITER = 10
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)

WRITER_SCRIPT = """
import sys
from datetime import UTC, datetime
from pathlib import Path
from tq.storage.configuration import ConfigurationFile
from tq.storage.task_store import TaskStore

store = TaskStore(Path(sys.argv[1]), ConfigurationFile().read())
for number in range(int(sys.argv[3])):
    store.add(f"{sys.argv[2]}-{number}", None, datetime.now(UTC))
store.close()
"""


def _start_writer(db_path: Path, tag: str) -> subprocess.Popen[str]:
    return subprocess.Popen(
        [sys.executable, "-I", "-c", WRITER_SCRIPT, str(db_path), tag, str(TASKS_PER_WRITER)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def _read_all(db_path: Path) -> list[sqlite3.Row]:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


def test_several_processes_creating_and_writing_at_once_all_succeed_with_distinct_ids(
    tmp_path: Path,
) -> None:
    # Many rounds on a database that does not exist yet: the first-run race
    # (creating the file, switching to WAL, creating the table) only shows up
    # some of the time, so one round is not enough to trust.
    for round_number in range(6):
        db_path = tmp_path / f"round-{round_number}.db"
        writers = [_start_writer(db_path, tag) for tag in "abcde"]
        results = [(*writer.communicate(timeout=60), writer.returncode) for writer in writers]

        for _, errors, code in results:
            assert code == 0, f"round {round_number}: {errors}"
        rows = _read_all(db_path)
        assert len(rows) == 5 * TASKS_PER_WRITER
        assert len({row["id"] for row in rows}) == 5 * TASKS_PER_WRITER


def _database_path() -> Path:
    return database_path(Environment.of_this_process(), SETTINGS)


def test_a_writer_killed_between_insert_and_commit_leaves_no_partial_row() -> None:
    path = _database_path()
    TaskStore(path, SETTINGS).close()  # an existing database with the schema in place

    crash_writer.kill_writer_mid_transaction()

    assert _read_all(path) == []
    connection = sqlite3.connect(path)
    try:
        assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    finally:
        connection.close()


def test_the_database_keeps_working_after_a_writer_was_killed() -> None:
    path = _database_path()
    survivor = TaskStore(path, SETTINGS)
    survivor.add("before the crash", None, NOW)
    survivor.close()

    crash_writer.kill_writer_mid_transaction()

    after = TaskStore(path, SETTINGS)
    try:
        task = after.add("after the crash", None, NOW)
    finally:
        after.close()
    assert [row["title"] for row in _read_all(path)] == ["before the crash", "after the crash"]
    assert task.id == _read_all(path)[-1]["id"]


def test_a_writer_killed_while_the_database_is_being_created_leaves_a_usable_file() -> None:
    crash_writer.kill_writer_mid_transaction()  # first run: the child creates the database

    path = _database_path()
    store = TaskStore(path, SETTINGS)
    try:
        store.add("fresh start", None, NOW)
    finally:
        store.close()
    assert [row["title"] for row in _read_all(path)] == ["fresh start"]


def test_ensure_schema_on_a_current_database_does_not_wait_for_a_writer(tmp_path: Path) -> None:
    db_path = tmp_path / "tq.db"
    TaskStore(db_path, SETTINGS).close()  # a database in the current schema
    holder = sqlite3.connect(db_path, isolation_level=None)
    reader = sqlite3.connect(db_path, timeout=0.5, isolation_level=None)
    try:
        holder.execute("BEGIN IMMEDIATE")
        started = time.monotonic()
        ensure_schema(reader, db_path, SETTINGS.command)  # must return, not raise "busy"
        assert time.monotonic() - started < 0.4  # well under the 0.5 s busy timeout
    finally:
        reader.close()
        holder.execute("ROLLBACK")
        holder.close()


def test_listing_while_another_process_keeps_adding_always_works_and_sees_whole_tasks(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "tq.db"
    TaskStore(db_path, SETTINGS).close()
    writer = _start_writer(db_path, "w")  # adds TASKS_PER_WRITER tasks while we read
    reader = TaskStore(db_path, SETTINGS)
    counts = []
    try:
        while writer.poll() is None:
            tasks = reader.all_tasks()
            assert [task.id for task in tasks] == list(range(1, len(tasks) + 1))  # no gaps
            counts.append(len(tasks))
        final = reader.all_tasks()
    finally:
        reader.close()
    _, errors = writer.communicate(timeout=60)
    assert writer.returncode == 0, errors
    assert counts == sorted(counts)  # tasks only ever appear, never vanish
    assert len(final) == TASKS_PER_WRITER
