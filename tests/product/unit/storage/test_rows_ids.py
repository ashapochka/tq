"""Tests of loading tasks by ID at the edges: IDs that cannot exist, and many IDs."""

import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.errors import UnknownTaskError
from tq.storage import rows
from tq.storage.connection import open_connection
from tq.storage.schema import ensure_schema

SETTINGS = configured_settings()
LARGEST = 2**63 - 1


@pytest.fixture
def connection(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    """A fresh database holding tasks #1 to #1000."""
    connection = open_connection(tmp_path / "tq.db", SETTINGS.busy_timeout_seconds)
    ensure_schema(connection, tmp_path / "tq.db", SETTINGS.command)
    with connection:
        connection.execute("BEGIN")
        connection.executemany(
            "INSERT INTO tasks (title, created_utc) VALUES (?, 1795000000)",
            [(f"task {n}",) for n in range(1, 1001)],
        )
    yield connection
    connection.close()


@pytest.mark.parametrize("task_id", [LARGEST, LARGEST + 1, 10**20])
def test_an_id_that_cannot_exist_is_reported_missing(
    connection: sqlite3.Connection, task_id: int
) -> None:
    with pytest.raises(UnknownTaskError) as raised:
        rows.load_tasks(connection, [1, task_id])
    assert raised.value.ids == [task_id]


def test_the_largest_storable_id_is_queried(connection: sqlite3.Connection) -> None:
    connection.execute("INSERT INTO tasks (id, title, created_utc) VALUES (?, 'top', 1)", [LARGEST])
    assert [task.title for task in rows.load_tasks(connection, [LARGEST])] == ["top"]


def test_a_thousand_ids_are_loaded_in_order(connection: sqlite3.Connection) -> None:
    ids = list(range(1000, 0, -1))
    assert [task.id for task in rows.load_tasks(connection, ids)] == ids


def test_ids_are_queried_in_chunks(connection: sqlite3.Connection) -> None:
    statements: list[str] = []
    connection.set_trace_callback(statements.append)
    rows.load_tasks(connection, list(range(1, 1001)))
    connection.set_trace_callback(None)
    selects = [s for s in statements if s.startswith("SELECT")]
    assert rows.QUERY_CHUNK <= 999  # older SQLite allows 999 values in one statement
    assert len(selects) == 2
