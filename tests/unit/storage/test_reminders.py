"""Tests of the reminder claim and of ``open_existing_connection`` (design D1, FT-3)."""

import gc
import itertools
import sqlite3
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.settings import Settings
from tq.domain.task import Task
from tq.storage import reminders
from tq.storage.connection import open_existing_connection
from tq.storage.failures import DatabaseBusyError, NotADatabaseError
from tq.storage.reminders import claim_due_tasks
from tq.storage.rows import QUERY_CHUNK
from tq.storage.schema import SCHEMA_VERSION, DatabaseVersionError, ensure_schema
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 29, 12, 0, 30, 400000, tzinfo=UTC)
PAST = NOW - timedelta(hours=1)
FUTURE = NOW + timedelta(hours=1)


def new_database(tmp_path: Path) -> Path:
    path = tmp_path / "tq.db"
    TaskStore(path, SETTINGS).close()
    return path


def add(path: Path, title: str, due: datetime | None) -> Task:
    store = TaskStore(path, SETTINGS)
    try:
        return store.add(title, due, PAST)
    finally:
        store.close()


def sql(path: Path, statement: str, *parameters: object) -> list[tuple[object, ...]]:
    connection = sqlite3.connect(path)
    try:
        with connection:
            return connection.execute(statement, parameters).fetchall()
    finally:
        connection.close()


def announced(path: Path) -> dict[int, object]:
    return dict(sql(path, "SELECT id, announced_utc FROM tasks"))


def settings_with(timeout: float) -> Settings:
    return replace(SETTINGS, reminder_busy_timeout_seconds=timeout)


def test_a_due_task_is_claimed_and_marked_with_now_in_whole_seconds(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    task = add(path, "due", PAST)
    claimed = claim_due_tasks(path, NOW, SETTINGS)
    assert claimed == [task]
    assert announced(path) == {task.id: int(NOW.timestamp())}


def test_a_second_claim_returns_nothing(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    add(path, "due", PAST)
    assert len(claim_due_tasks(path, NOW, SETTINGS)) == 1
    assert claim_due_tasks(path, NOW + timedelta(minutes=1), SETTINGS) == []


def test_tasks_come_earliest_due_first_then_lowest_id(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    late = add(path, "late", PAST)
    early = add(path, "early", PAST - timedelta(days=1))
    same = add(path, "same as late", PAST)
    claimed = claim_due_tasks(path, NOW, SETTINGS)
    assert [task.id for task in claimed] == [early.id, late.id, same.id]


def test_a_task_due_exactly_now_is_claimed(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    task = add(path, "now", NOW.replace(microsecond=0))
    assert claim_due_tasks(path, NOW.replace(microsecond=0), SETTINGS) == [task]


def test_more_tasks_than_one_chunk_are_all_claimed_in_order(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    count = QUERY_CHUNK * 2 + 7
    due = int(PAST.timestamp())
    created = int(PAST.timestamp())
    connection = sqlite3.connect(path)
    try:
        with connection:
            connection.executemany(
                "INSERT INTO tasks (title, due_utc, created_utc) VALUES (?, ?, ?)",
                [(f"t{n}", due, created) for n in range(count)],
            )
    finally:
        connection.close()
    claimed = claim_due_tasks(path, NOW, SETTINGS)
    assert [task.id for task in claimed] == list(range(1, count + 1))
    assert set(announced(path).values()) == {int(NOW.timestamp())}


def test_a_missing_file_gives_nothing_and_creates_neither_it_nor_its_folder(
    tmp_path: Path,
) -> None:
    path = tmp_path / "folder" / "tq.db"
    assert claim_due_tasks(path, NOW, SETTINGS) == []
    assert not path.exists()
    assert not path.parent.exists()


def test_an_older_schema_version_gives_nothing_and_is_not_changed(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    task = add(path, "due", PAST)
    sql(path, "PRAGMA user_version = 2")
    assert claim_due_tasks(path, NOW, SETTINGS) == []
    assert sql(path, "PRAGMA user_version") == [(2,)]
    assert announced(path) == {task.id: None}


def test_a_newer_schema_version_is_refused_as_every_command_refuses_it(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    task = add(path, "due", PAST)
    newer = SCHEMA_VERSION + 1
    sql(path, f"PRAGMA user_version = {newer}")
    connection = sqlite3.connect(path)
    try:
        with pytest.raises(DatabaseVersionError) as expected:
            ensure_schema(connection, path, SETTINGS.command)
    finally:
        connection.close()
    with pytest.raises(DatabaseVersionError) as caught:
        claim_due_tasks(path, NOW, SETTINGS)
    assert str(caught.value) == str(expected.value)
    assert str(path) in str(caught.value)
    assert sql(path, "PRAGMA user_version") == [(newer,)]
    assert announced(path) == {task.id: None}


def test_a_task_claimed_while_waiting_for_the_lock_is_not_claimed_twice(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Closes a coverage gap (passes by design): the re-select under the lock."""
    path = new_database(tmp_path)
    first = add(path, "one", PAST)
    second = add(path, "two", PAST)
    real = reminders.transaction

    @contextmanager
    def competing(connection: sqlite3.Connection) -> Iterator[None]:
        monkeypatch.setattr(reminders, "transaction", real)
        assert len(claim_due_tasks(path, NOW, SETTINGS)) == 2
        with real(connection):
            yield

    monkeypatch.setattr(reminders, "transaction", competing)
    assert claim_due_tasks(path, NOW, SETTINGS) == []
    assert announced(path) == {first.id: int(NOW.timestamp()), second.id: int(NOW.timestamp())}


def test_a_blocked_writer_does_not_delay_a_check_when_nothing_is_due(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    add(path, "later", FUTURE)
    holder = sqlite3.connect(path, isolation_level=None)
    try:
        holder.execute("BEGIN IMMEDIATE")
        started = time.monotonic()
        assert claim_due_tasks(path, NOW, settings_with(5.0)) == []
        assert time.monotonic() - started < 0.5
    finally:
        holder.close()


def test_a_claim_that_finds_the_database_locked_is_busy_within_the_timeout(
    tmp_path: Path,
) -> None:
    path = new_database(tmp_path)
    task = add(path, "due", PAST)
    holder = sqlite3.connect(path, isolation_level=None)
    try:
        holder.execute("BEGIN IMMEDIATE")
        started = time.monotonic()
        with pytest.raises(DatabaseBusyError):
            claim_due_tasks(path, NOW, settings_with(0.2))
        assert time.monotonic() - started < 1.5
    finally:
        holder.close()
    assert announced(path) == {task.id: None}


def test_a_file_that_is_not_a_database_is_reported(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    path.write_text("this is not a database, " * 100, encoding="utf-8")
    with pytest.raises(NotADatabaseError):
        claim_due_tasks(path, NOW, SETTINGS)


def test_the_claim_returns_exactly_the_active_overdue_tasks_not_yet_reminded(
    tmp_path: Path,
) -> None:
    path = new_database(tmp_path)
    due_times = {"past": PAST, "now": NOW, "future": FUTURE, "none": None}
    flags = list(itertools.product([False, True], [False, True], due_times, [False, True]))
    reminded: set[int] = set()
    for done, removed, due_name, was_reminded in flags:
        task = add(path, f"{done}-{removed}-{due_name}-{was_reminded}", due_times[due_name])
        if done:
            sql(path, "UPDATE tasks SET completed_utc = ? WHERE id = ?", 1, task.id)
        if removed:
            sql(path, "UPDATE tasks SET removed_utc = ? WHERE id = ?", 1, task.id)
        if was_reminded:
            sql(path, "UPDATE tasks SET announced_utc = ? WHERE id = ?", 1, task.id)
            reminded.add(task.id)
    store = TaskStore(path, SETTINGS)
    try:
        everything = store.all_tasks()
    finally:
        store.close()
    expected = [
        task.id
        for task in everything
        if task.is_active and task.is_overdue(NOW) and task.id not in reminded
    ]
    assert expected  # the combinations hold some task to claim
    assert [task.id for task in claim_due_tasks(path, NOW, SETTINGS)] == sorted(
        expected, key=lambda id_: (next(t.due for t in everything if t.id == id_), id_)
    )


CLAIMER = """
import sys
from datetime import UTC, datetime
from dataclasses import replace
from pathlib import Path
from tq.storage.configuration import ConfigurationFile
from tq.storage.reminders import claim_due_tasks

settings = replace(ConfigurationFile().read(), reminder_busy_timeout_seconds=10.0)
now = datetime.fromtimestamp(int(sys.argv[2]), UTC)
print(*[task.id for task in claim_due_tasks(Path(sys.argv[1]), now, settings)])
"""


def test_two_claims_racing_on_one_file_claim_each_task_once(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    count = 60
    for number in range(count):
        add(path, f"t{number}", PAST)
    command = [sys.executable, "-I", "-c", CLAIMER, str(path), str(int(NOW.timestamp()))]
    racers = [
        subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for _ in range(2)
    ]
    claimed: list[int] = []
    for racer in racers:
        output, errors = racer.communicate(timeout=60)
        assert racer.returncode == 0, errors
        claimed += [int(word) for word in output.split()]
    assert sorted(claimed) == list(range(1, count + 1))


def test_an_existing_file_opens_with_full_synchronization(tmp_path: Path) -> None:
    path = new_database(tmp_path)
    connection = open_existing_connection(path, 1.0)
    try:
        assert connection.execute("PRAGMA synchronous").fetchone()[0] == 2  # FULL
        assert connection.execute("SELECT count(*) FROM tasks").fetchone() == (0,)
    finally:
        connection.close()


def test_a_file_that_is_not_a_database_is_refused_and_its_connection_closed(
    tmp_path: Path,
) -> None:
    path = tmp_path / "tq.db"
    path.write_text("this is text, not a database " * 20, encoding="utf-8")
    with pytest.raises(sqlite3.DatabaseError, match="not a database"):
        open_existing_connection(path, 1.0)
    # An unclosed connection warns when collected; filterwarnings turns that into an error.
    gc.collect()


def test_a_missing_file_is_refused_and_not_created(tmp_path: Path) -> None:
    path = tmp_path / "tq.db"
    with pytest.raises(sqlite3.OperationalError):
        open_existing_connection(path, 1.0)
    assert not path.exists()
