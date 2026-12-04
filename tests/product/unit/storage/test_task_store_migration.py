"""Tests of the priority column and of upgrading a database made by the first version."""

import sqlite3
import subprocess
import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from qa_lib.old_database import EARLIER_TITLES, build_version_1_database
from support.configuration import configured_settings
from tq.domain.errors import TqError
from tq.domain.priority import Priority
from tq.storage.schema import (
    SCHEMA_VERSION,
    DatabaseVersionError,
    ensure_schema,
    newer_version_error,
)
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "data" / "tq.db"


def rows(db_path: Path) -> list[sqlite3.Row]:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


def columns(db_path: Path) -> list[str]:
    connection = sqlite3.connect(db_path)
    try:
        return [row[1] for row in connection.execute("PRAGMA table_info(tasks)")]
    finally:
        connection.close()


def version(db_path: Path) -> int:
    connection = sqlite3.connect(db_path)
    try:
        return int(connection.execute("PRAGMA user_version").fetchone()[0])
    finally:
        connection.close()


# --- a new database --------------------------------------------------------


def test_a_new_database_has_the_priority_column(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    TaskStore(db_path, SETTINGS).close()
    assert "priority" in columns(db_path)
    assert version(db_path) == 3


def test_priority_defaults_to_medium_in_the_database_itself(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    TaskStore(db_path, SETTINGS).close()
    connection = sqlite3.connect(db_path)
    connection.execute("INSERT INTO tasks (title, created_utc) VALUES ('x', 0)")
    connection.commit()
    connection.close()
    assert rows(db_path)[0]["priority"] == 2


@pytest.mark.parametrize("bad", [0, 4, -1, 99])
def test_the_database_rejects_a_priority_outside_one_to_three(db_path: Path, bad: int) -> None:
    db_path.parent.mkdir(parents=True)
    TaskStore(db_path, SETTINGS).close()
    connection = sqlite3.connect(db_path)
    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO tasks (title, created_utc, priority) VALUES ('x', 0, ?)", (bad,)
            )
    finally:
        connection.close()


# --- adding with a priority ------------------------------------------------


@pytest.mark.parametrize("priority", list(Priority))
def test_add_stores_and_returns_the_priority(db_path: Path, priority: Priority) -> None:
    db_path.parent.mkdir(parents=True)
    store = TaskStore(db_path, SETTINGS)
    try:
        task = store.add("x", None, NOW, priority)
    finally:
        store.close()
    assert task.priority is priority
    assert rows(db_path)[0]["priority"] == int(priority)


def test_add_without_a_priority_means_medium(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    store = TaskStore(db_path, SETTINGS)
    try:
        assert store.add("x", None, NOW).priority is Priority.MEDIUM
    finally:
        store.close()
    assert rows(db_path)[0]["priority"] == 2


# --- upgrading a version 1 database ----------------------------------------


def test_a_version_1_database_is_upgraded_keeping_every_task(db_path: Path) -> None:
    build_version_1_database(db_path)
    before = [dict(row) for row in rows(db_path)]
    assert "priority" not in columns(db_path)

    TaskStore(db_path, SETTINGS).close()

    after = [dict(row) for row in rows(db_path)]
    assert version(db_path) == 3
    assert [row["title"] for row in after] == list(EARLIER_TITLES)
    assert [row["priority"] for row in after] == [2, 2]
    for old, new in zip(before, after, strict=True):
        assert {key: new[key] for key in old} == old  # nothing else about them changed


def test_new_tasks_can_be_added_after_the_upgrade(db_path: Path) -> None:
    build_version_1_database(db_path)
    store = TaskStore(db_path, SETTINGS)
    try:
        task = store.add("new", None, NOW, Priority.HIGH)
    finally:
        store.close()
    assert task.id == 3  # the numbering continues
    assert [row["priority"] for row in rows(db_path)] == [2, 2, 1]


def test_opening_an_upgraded_database_again_changes_nothing(db_path: Path) -> None:
    build_version_1_database(db_path)
    TaskStore(db_path, SETTINGS).close()
    first = [dict(row) for row in rows(db_path)]
    TaskStore(db_path, SETTINGS).close()
    assert [dict(row) for row in rows(db_path)] == first
    assert columns(db_path).count("priority") == 1


class FailsWhenVersionIsBumped:
    """A connection that breaks at the last step of the upgrade."""

    def __init__(self, real: sqlite3.Connection) -> None:
        self._real = real

    def execute(self, sql: str, *args: object) -> sqlite3.Cursor:
        if "user_version = 3" in sql:
            raise RuntimeError("power cut")
        return self._real.execute(sql, *args)

    def __getattr__(self, name: str) -> object:
        return getattr(self._real, name)


def test_an_upgrade_that_fails_partway_leaves_the_database_as_it_was(
    db_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    build_version_1_database(db_path)
    real_connect = sqlite3.connect
    opened: list[FailsWhenVersionIsBumped] = []

    def connect(*args: object, **kwargs: object) -> FailsWhenVersionIsBumped:
        opened.append(FailsWhenVersionIsBumped(real_connect(*args, **kwargs)))
        return opened[-1]

    from tq.storage import connection as storage_connection

    with monkeypatch.context() as patch:
        patch.setattr(storage_connection.sqlite3, "connect", connect)
        with pytest.raises(RuntimeError, match="power cut"):
            TaskStore(db_path, SETTINGS)

    with pytest.raises(sqlite3.ProgrammingError):
        opened[0].execute("SELECT 1")  # the failed store closed its connection
    assert version(db_path) == 1
    assert "priority" not in columns(db_path)  # the ALTER TABLE was rolled back
    assert [row["title"] for row in rows(db_path)] == list(EARLIER_TITLES)

    TaskStore(db_path, SETTINGS).close()  # the next open finishes the job
    assert version(db_path) == 3
    assert "priority" in columns(db_path)


# --- a database from a newer tq --------------------------------------------


def test_a_database_made_by_a_newer_version_is_refused_untouched(db_path: Path) -> None:
    build_version_1_database(db_path)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA user_version = 99")
    connection.close()

    with pytest.raises(DatabaseVersionError) as caught:
        TaskStore(db_path, SETTINGS)

    assert "newer" in str(caught.value)
    assert "99" in str(caught.value)
    assert f"version of {SETTINGS.command} " in str(caught.value)
    assert version(db_path) == 99
    assert "priority" not in columns(db_path)
    assert [row["title"] for row in rows(db_path)] == list(EARLIER_TITLES)


def test_a_newer_database_under_another_programs_lock_is_refused_at_once(db_path: Path) -> None:
    db_path.parent.mkdir()
    connection = sqlite3.connect(db_path)  # rollback-journal mode, as a newer tq's file may be
    connection.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY)")
    connection.execute("PRAGMA user_version = 1000")
    assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
    connection.close()
    quick = replace(SETTINGS, busy_timeout_seconds=0.1)
    holder = sqlite3.connect(db_path, isolation_level=None)
    holder.execute("BEGIN IMMEDIATE")
    try:
        with pytest.raises(DatabaseVersionError):
            TaskStore(db_path, quick)
    finally:
        holder.execute("ROLLBACK")
        holder.close()


def test_the_refusal_names_the_file_and_is_exact(db_path: Path) -> None:
    build_version_1_database(db_path)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA user_version = 1000")
    connection.close()

    with pytest.raises(DatabaseVersionError) as caught:
        TaskStore(db_path, SETTINGS)

    assert str(caught.value) == (
        f"The task database {db_path} was made by a newer version of {SETTINGS.command} "
        f"(schema 1000; this version understands up to {SCHEMA_VERSION}). "
        "Upgrade this program instead of using the file."
    )


def test_newer_version_error_builds_the_same_message(db_path: Path) -> None:
    error = newer_version_error(db_path, 1000, "tqx")
    assert isinstance(error, DatabaseVersionError)
    assert str(error) == (
        f"The task database {db_path} was made by a newer version of tqx "
        f"(schema 1000; this version understands up to {SCHEMA_VERSION}). "
        "Upgrade this program instead of using the file."
    )


def test_ensure_schema_refuses_a_newer_database_naming_the_file(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True)
    connection = sqlite3.connect(db_path)
    try:
        connection.execute("PRAGMA user_version = 1000")
        with pytest.raises(DatabaseVersionError, match="newer version of tqx ") as caught:
            ensure_schema(connection, db_path, "tqx")
    finally:
        connection.close()
    assert str(db_path) in str(caught.value)
    assert version(db_path) == 1000


def test_the_refusal_names_the_command_it_is_given(db_path: Path) -> None:
    build_version_1_database(db_path)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA user_version = 99")
    connection.close()

    with pytest.raises(DatabaseVersionError, match="newer version of tqx "):
        TaskStore(db_path, replace(SETTINGS, command="tqx"))


def test_the_refusal_is_a_tq_error() -> None:
    assert issubclass(DatabaseVersionError, TqError)


# --- several programs upgrading at once ------------------------------------

UPGRADER = """
import sys
from pathlib import Path
from tq.storage.configuration import ConfigurationFile
from tq.storage.task_store import TaskStore

TaskStore(Path(sys.argv[1]), ConfigurationFile().read()).close()
"""


def test_several_programs_upgrading_the_same_database_at_once_all_succeed(
    tmp_path: Path,
) -> None:
    for round_number in range(4):
        path = tmp_path / f"round-{round_number}" / "tq.db"
        build_version_1_database(path)
        processes = [
            subprocess.Popen(
                [sys.executable, "-I", "-c", UPGRADER, str(path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            for _ in range(5)
        ]
        results = [(*process.communicate(timeout=60), process.returncode) for process in processes]
        for _, errors, code in results:
            assert code == 0, f"round {round_number}: {errors}"
        assert version(path) == 3
        assert columns(path).count("priority") == 1
        assert [row["priority"] for row in rows(path)] == [2, 2]
