"""End-to-end tests of priorities: the installed ``tq``, real processes, real files."""

import sqlite3
import subprocess
from pathlib import Path

import pytest

from support.old_database import EARLIER_TITLES, build_version_1_database


def stored(data_home: Path) -> list[sqlite3.Row]:
    connection = sqlite3.connect(data_home / "tq" / "tq.db")
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


def schema_version(data_home: Path) -> int:
    connection = sqlite3.connect(data_home / "tq" / "tq.db")
    try:
        return int(connection.execute("PRAGMA user_version").fetchone()[0])
    finally:
        connection.close()


@pytest.mark.parametrize(
    ("args", "priority", "tag"),
    [
        (["--priority", "high"], 1, "[high]"),
        (["-p", "low"], 3, "[low]"),
        (["-p", "L"], 3, "[low]"),
        (["-p", "1"], 1, "[high]"),
        (["-p", "3"], 3, "[low]"),
        (["-p", "Medium"], 2, None),
        (["-p", "m"], 2, None),
        ([], 2, None),
    ],
)
def test_every_way_of_giving_a_priority(
    args: list[str], priority: int, tag: str | None, tq, data_home: Path
) -> None:
    result = tq("add", "call", "dentist", *args)
    assert result.returncode == 0, result.stderr
    expected = "added #1  call dentist" + (f"  {tag}" if tag else "") + "\n"
    assert result.stdout == expected
    (row,) = stored(data_home)
    assert row["priority"] == priority
    assert row["title"] == "call dentist"


def test_priority_before_the_title_and_with_a_due_time(tq, data_home: Path) -> None:
    result = tq("add", "-p", "h", "call", "dentist", "--due", "2099-01-01 09:00")
    assert result.stdout == "added #1  call dentist  [high]  (due Thu 1 Jan 2099 09:00)\n"
    (row,) = stored(data_home)
    assert (row["priority"], row["title"]) == (1, "call dentist")


@pytest.mark.parametrize("value", ["urgent", "4", "0"])
def test_an_invalid_priority_is_refused_with_one_line_and_nothing_stored(
    value: str, tq, data_home: Path
) -> None:
    result = tq("add", "call", "dentist", "-p", value)
    assert result.returncode == 1
    assert result.stdout == ""
    assert len(result.stderr.splitlines()) == 1
    assert result.stderr.startswith("tq: ")
    for accepted in ("high", "medium", "low"):
        assert accepted in result.stderr
    assert not (data_home / "tq" / "tq.db").exists() or stored(data_home) == []


def test_a_priority_option_without_a_value_exits_two(tq, data_home: Path) -> None:
    assert tq("add", "x", "-p").returncode == 2


# --- a database made by the previous version -------------------------------


def test_a_database_from_the_previous_version_is_upgraded_on_the_first_add(
    tq, data_home: Path
) -> None:
    build_version_1_database(data_home / "tq" / "tq.db")
    assert schema_version(data_home) == 1

    result = tq("add", "call", "dentist", "-p", "high")

    assert result.returncode == 0, result.stderr
    assert result.stdout == "added #3  call dentist  [high]\n"  # numbering continues
    assert schema_version(data_home) == 2
    rows = stored(data_home)
    assert [row["title"] for row in rows] == [*EARLIER_TITLES, "call dentist"]
    assert [row["priority"] for row in rows] == [2, 2, 1]


def test_several_commands_upgrading_the_same_old_database_at_once(
    tq_executable: Path, tq_env: dict[str, str], data_home: Path
) -> None:
    build_version_1_database(data_home / "tq" / "tq.db")
    processes = [
        subprocess.Popen(
            [str(tq_executable), "add", f"task {n}", "-p", "high"],
            env=tq_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for n in range(6)
    ]
    outputs = [process.communicate(timeout=60) for process in processes]
    assert [process.returncode for process in processes] == [0] * 6, outputs
    assert schema_version(data_home) == 2
    rows = stored(data_home)
    assert len(rows) == 2 + 6
    assert len({row["id"] for row in rows}) == 8
    assert [row["priority"] for row in rows[:2]] == [2, 2]
    assert [row["priority"] for row in rows[2:]] == [1] * 6


def test_a_database_from_a_newer_tq_is_refused_and_left_alone(tq, data_home: Path) -> None:
    build_version_1_database(data_home / "tq" / "tq.db")
    connection = sqlite3.connect(data_home / "tq" / "tq.db")
    connection.execute("PRAGMA user_version = 99")
    connection.close()

    result = tq("add", "x")

    assert result.returncode == 1
    assert len(result.stderr.splitlines()) == 1
    assert "newer" in result.stderr
    assert schema_version(data_home) == 99
    assert [row["title"] for row in stored(data_home)] == list(EARLIER_TITLES)
