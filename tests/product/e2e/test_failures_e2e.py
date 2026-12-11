"""End-to-end: the installed ``tq`` fails in one line, never with a traceback.

These run the real command as a subprocess, with real permissions, a real lock
held by another process for longer than the real 5-second busy timeout, and a
real shell pipe into ``head``.
"""

import os
import sqlite3
import stat
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from support.configuration import configured_settings
from support.steps_failures import seed_active_tasks

SETTINGS = configured_settings()
Run = Callable[..., subprocess.CompletedProcess[str]]
needs_permissions = pytest.mark.skipif(
    os.geteuid() == 0, reason="root ignores file permissions, so the failure cannot be produced"
)

HOLD_LOCK = """
import sqlite3, sys
lock = sqlite3.connect(sys.argv[1], isolation_level=None)
lock.execute("BEGIN IMMEDIATE")
print("locked", flush=True)
sys.stdin.read()  # holds the lock until the test closes this input
lock.execute("ROLLBACK")
"""


@pytest.fixture
def folder(data_home: Path) -> Iterator[Path]:
    """The data location, made writable again after the test."""
    location = data_home / SETTINGS.data_directory
    yield location
    for path in (data_home, location):
        if path.exists():
            path.chmod(stat.S_IRWXU)


def assert_one_clean_line(result: subprocess.CompletedProcess[str]) -> str:
    assert result.returncode == 1, result
    assert "Traceback" not in result.stderr
    lines = result.stderr.splitlines()
    assert len(lines) == 1, result.stderr
    assert lines[0].startswith("tq: ")
    return lines[0]


def test_a_damaged_database_is_reported_with_the_ways_to_save_it(tq: Run, folder: Path) -> None:
    folder.mkdir(parents=True)
    database = folder / SETTINGS.database_file
    seed_active_tasks(database, 200)
    connection = sqlite3.connect(database)
    page_size = connection.execute("PRAGMA page_size").fetchone()[0]
    connection.close()
    size = database.stat().st_size
    with database.open("r+b") as file:
        file.seek(page_size)
        file.write(b"\xff" * (size - page_size))
    damaged = database.read_bytes()
    line = assert_one_clean_line(tq("list"))
    assert line.startswith("tq: The task database ")
    assert str(database) in line
    for phrase in ("damaged", "not been changed", ".recover", "backup", "move it aside"):
        assert phrase in line
    assert database.read_bytes() == damaged


def test_a_database_from_a_newer_tq_is_refused_naming_the_file(tq: Run, folder: Path) -> None:
    assert tq("add", "existing").returncode == 0
    database = folder / SETTINGS.database_file
    connection = sqlite3.connect(database)
    connection.execute("PRAGMA user_version = 1000")
    connection.close()
    before = database.read_bytes()
    line = assert_one_clean_line(tq("list"))
    assert line == (
        f"tq: The task database {database} was made by a newer version of tq "
        "(schema 1000; this version understands up to 3). "
        "Upgrade this program instead of using the file."
    )
    assert database.read_bytes() == before
    assert_one_clean_line(tq("watch", "--once"))


@pytest.mark.parametrize("command", [("add", "first task"), ("watch", "--once")])
def test_a_folder_in_place_of_the_database_is_reported_and_left_alone(
    tq: Run, folder: Path, command: tuple[str, ...]
) -> None:
    database = folder / SETTINGS.database_file
    database.mkdir(parents=True)
    (database / "note.txt").write_text("keep me\n")
    line = assert_one_clean_line(tq(*command))
    assert line == (
        f"tq: {database} is a folder, not a tq task database. "
        "It has not been changed; move it aside to start a new one."
    )
    assert [file.name for file in database.iterdir()] == ["note.txt"]
    assert (database / "note.txt").read_text() == "keep me\n"


@needs_permissions
@pytest.mark.parametrize(
    ("command", "shut"),
    [
        pytest.param(("list",), lambda folder: folder, id="list-with-the-data-folder-shut"),
        pytest.param(
            ("watch", "--once"), lambda folder: folder, id="watch-with-the-data-folder-shut"
        ),
        pytest.param(
            ("watch", "--once"),
            lambda folder: folder.parent,
            id="watch-with-the-folder-above-it-shut",
        ),
    ],
)
def test_a_data_location_that_cannot_be_opened_is_reported(
    tq: Run,
    folder: Path,
    command: tuple[str, ...],
    shut: Callable[[Path], Path],
) -> None:
    assert tq("add", "first").returncode == 0
    # readable and writable but not searchable: only a check of search permission refuses it
    shut(folder).chmod(0o600)
    line = assert_one_clean_line(tq(*command))
    assert line == (
        f"tq: Cannot open the data location {folder}: permission denied. "
        "Check that you may open that folder and read and write the files in it."
    )
    folder.parent.chmod(stat.S_IRWXU)
    folder.chmod(stat.S_IRWXU)
    assert "first" in tq("list").stdout


def test_a_lock_held_past_the_real_timeout(tq: Run, folder: Path) -> None:
    assert tq("add", "existing").returncode == 0
    holder = subprocess.Popen(
        [sys.executable, "-c", HOLD_LOCK, str(folder / SETTINGS.database_file)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout is not None
        assert holder.stdout.readline().strip() == "locked"
        started = time.monotonic()
        line = assert_one_clean_line(tq("add", "call dentist"))
        # it waited the whole timeout first
        assert time.monotonic() - started >= SETTINGS.busy_timeout_seconds
        assert "busy" in line
    finally:
        if holder.stdin is not None:
            holder.stdin.close()
        holder.wait(timeout=15)
        if holder.stdout is not None:
            holder.stdout.close()
    assert "call dentist" not in tq("list").stdout


HOLD_LOCK_ONE_SECOND = """
import sqlite3, sys, time
lock = sqlite3.connect(sys.argv[1], isolation_level=None)
lock.execute("BEGIN IMMEDIATE")
print("locked", flush=True)
time.sleep(1.0)
lock.execute("ROLLBACK")
"""


def test_a_lock_held_for_a_moment_is_waited_for(tq: Run, folder: Path) -> None:
    assert tq("add", "existing").returncode == 0
    holder = subprocess.Popen(
        [sys.executable, "-c", HOLD_LOCK_ONE_SECOND, str(folder / SETTINGS.database_file)],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout is not None
        assert holder.stdout.readline().strip() == "locked"
        result = tq("add", "call dentist")
    finally:
        holder.wait(timeout=15)
        if holder.stdout is not None:
            holder.stdout.close()
    assert (result.returncode, result.stderr) == (0, "")
    assert result.stdout.strip() == "added #2  call dentist"
    assert "call dentist" in tq("list").stdout


def test_a_closed_pipe_ends_quietly(
    tq_executable: Path, tq_env: dict[str, str], folder: Path
) -> None:
    folder.mkdir(parents=True)
    # 20 000 lines (about 500 KB) cannot all fit in a pipe's buffer (64 KB on Linux),
    # so tq is still writing when head has left. A short list fits and ends with 0.
    seed_active_tasks(folder / SETTINGS.database_file, 20_000)
    result = subprocess.run(
        ["bash", "-o", "pipefail", "-c", f"'{tq_executable}' list | head -1"],
        env=tq_env,
        capture_output=True,
        text=True,
    )
    assert result.stdout.startswith("#1 ")
    assert result.stderr == ""
    assert result.returncode == 141


def test_a_short_list_into_head_ends_normally(
    tq_executable: Path, tq_env: dict[str, str], folder: Path
) -> None:
    # Python writes to a pipe in chunks of up to 8192 bytes. The list must fit in one chunk,
    # so tq writes once, before head can leave; a longer list could meet a closed pipe (141).
    folder.mkdir(parents=True)
    seed_active_tasks(folder / SETTINGS.database_file, 20)
    listing = subprocess.run([str(tq_executable), "list"], env=tq_env, capture_output=True)
    assert 0 < len(listing.stdout) < 4096  # well under one 8192-byte write
    result = subprocess.run(
        ["bash", "-o", "pipefail", "-c", f"'{tq_executable}' list | head -1"],
        env=tq_env,
        capture_output=True,
        text=True,
    )
    assert (result.returncode, result.stderr) == (0, "")
