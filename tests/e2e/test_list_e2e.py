"""End-to-end tests of ``tq list``: the installed command, real processes and files."""

import sqlite3
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from support.configuration import configured_settings
from tq.domain.priority import Priority
from tq.storage.task_store import TaskStore


def test_a_new_database_has_no_tasks(tq) -> None:
    result = tq("list")
    assert (result.returncode, result.stdout, result.stderr) == (0, "No tasks.\n", "")


def test_tasks_added_with_real_commands_are_listed_most_urgent_first(tq) -> None:
    tomorrow = (datetime.now(UTC) + timedelta(days=1)).strftime("%Y-%m-%d")
    for args in (
        ["errand", "-p", "low"],
        ["whenever"],
        ["report", "-p", "high", "--due", f"{tomorrow} 09:00"],
        ["dated", "--due", f"{tomorrow} 17:00"],
        ["urgent", "-p", "high"],
    ):
        assert tq("add", *args).returncode == 0

    result = tq("list")

    assert result.returncode == 0
    assert result.stderr == ""
    lines = result.stdout.splitlines()
    expected = [
        ("#3", "report"),
        ("#5", "urgent"),
        ("#4", "dated"),
        ("#2", "whenever"),
        ("#1", "errand"),
    ]
    assert len(lines) == len(expected)
    for line, (task_id, title) in zip(lines, expected, strict=True):
        assert line.startswith(task_id + "  ")
        assert line.endswith("  " + title)


def test_every_line_has_the_documented_shape(tq) -> None:
    tq("add", "call dentist", "-p", "high", "--due", "2099-01-01 09:00")
    tq("add", "buy milk")
    lines = tq("list").stdout.splitlines()
    assert lines == [
        "#1  high  Thu 1 Jan 2099 09:00  call dentist",
        "#2  -     -                     buy milk",
    ]


def _rows(data_home: Path) -> list[tuple[object, ...]]:
    connection = sqlite3.connect(data_home / "tq" / "tq.db")
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


def test_listing_twice_gives_the_same_output_and_changes_nothing(tq, data_home: Path) -> None:
    tq("add", "a", "-p", "high", "--due", "+2h")
    tq("add", "b")
    rows_before = _rows(data_home)

    first, second = tq("list"), tq("list")

    assert first.returncode == second.returncode == 0
    assert first.stdout == second.stdout
    assert _rows(data_home) == rows_before


def test_a_past_due_time_is_marked_overdue(tq, data_home: Path) -> None:
    # Written straight into the store: a task whose due time is already in the past cannot be
    # made with `tq add` (it refuses past times), and waiting for a real due time to pass
    # would make the test slow.
    settings = configured_settings()
    path = data_home / settings.data_directory / settings.database_file
    path.parent.mkdir(parents=True)
    store = TaskStore(path, settings)
    try:
        long_ago = datetime(2020, 1, 1, 9, 0, tzinfo=UTC)
        store.add("stand-up", long_ago, long_ago, Priority.MEDIUM)
        store.add("later", datetime(2099, 1, 1, 9, 0, tzinfo=UTC), long_ago)
        store.add("no due", None, long_ago)
    finally:
        store.close()

    lines = tq("list").stdout.splitlines()

    assert lines == [
        "#1  -  Wed 1 Jan 2020 09:00 (overdue)  stand-up",
        "#2  -  Thu 1 Jan 2099 09:00            later",
        "#3  -  -                               no due",
    ]


def test_due_times_are_shown_in_the_users_time_zone(tq, tq_env: dict[str, str]) -> None:
    zone = {**tq_env, "TZ": "Etc/GMT-3"}  # UTC+03:00
    tq("add", "review", "--due", "2099-01-01 09:00", env=zone)
    assert tq("list", env=zone).stdout == "#1  -  Thu 1 Jan 2099 09:00  review\n"
    # The same stored moment, seen from UTC, is three hours earlier.
    assert tq("list").stdout == "#1  -  Thu 1 Jan 2099 06:00  review\n"


def test_an_extra_argument_is_a_usage_error(tq) -> None:
    tq("add", "buy milk")
    result = tq("list", "soon")
    assert result.returncode == 2
    assert "usage" in result.stderr.lower()
    assert result.stdout == ""


def test_help_lists_the_list_command(tq) -> None:
    assert "list" in tq("--help").stdout
    assert tq("list", "--help").returncode == 0


HOLD_LOCK = """
import sqlite3, sys, time
lock = sqlite3.connect(sys.argv[1], isolation_level=None)
lock.execute("BEGIN IMMEDIATE")
lock.execute("INSERT INTO tasks (title, created_utc) VALUES ('second', 0)")
print("locked", flush=True)
time.sleep(float(sys.argv[2]))
lock.execute("ROLLBACK")
"""


def test_listing_while_another_process_holds_the_write_lock(tq, data_home: Path) -> None:
    assert tq("add", "first").returncode == 0
    holder = subprocess.Popen(
        [sys.executable, "-I", "-c", HOLD_LOCK, str(data_home / "tq" / "tq.db"), "4"],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout is not None
        assert holder.stdout.readline().strip() == "locked"
        started = time.monotonic()
        result = tq("list")
        elapsed = time.monotonic() - started
    finally:
        holder.wait(timeout=15)
        if holder.stdout is not None:
            holder.stdout.close()
    assert (result.returncode, result.stdout, result.stderr) == (0, "#1  -  -  first\n", "")
    assert elapsed < 3  # well under the 5 s busy timeout


def test_listing_while_other_commands_keep_adding_always_works(
    tq_executable: Path, tq_env: dict[str, str]
) -> None:
    writers = [
        subprocess.Popen(
            [str(tq_executable), "add", f"task {n}", "-p", "high"],
            env=tq_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for n in range(8)
    ]
    listings = []
    while any(writer.poll() is None for writer in writers):
        listings.append(
            subprocess.run(
                [str(tq_executable), "list"],
                env=tq_env,
                capture_output=True,
                text=True,
                check=False,
            )
        )
    outputs = [writer.communicate(timeout=60) for writer in writers]

    assert [writer.returncode for writer in writers] == [0] * 8, outputs
    assert all(listing.returncode == 0 for listing in listings), [x.stderr for x in listings]
    final = subprocess.run(
        [str(tq_executable), "list"], env=tq_env, capture_output=True, text=True, check=False
    )
    assert len(final.stdout.splitlines()) == 8
