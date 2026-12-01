"""End-to-end tests: the installed ``tq`` command, a real clock, real processes."""

import os
import random
import sqlite3
import subprocess
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from support.e2e_helpers import database_path, stored_tasks


def utc_now() -> datetime:
    return datetime.now(UTC)


# --- titles ----------------------------------------------------------------


def test_title_prompt_reads_the_line_as_typed(tq, data_home: Path) -> None:
    result = tq("add", stdin="call mom & dad\n")
    assert result.returncode == 0
    assert "Title:" in result.stderr
    assert result.stdout == "added #1  call mom & dad\n"
    assert [row["title"] for row in stored_tasks(data_home)] == ["call mom & dad"]


def test_add_without_words_and_with_standard_input_closed_asks_for_a_title(
    tq_executable: Path, tq_env: dict[str, str], data_home: Path
) -> None:
    # `<&-` closes file descriptor 0, so Python sets sys.stdin to None.
    result = subprocess.run(
        ["sh", "-c", 'exec "$0" "$@" <&-', str(tq_executable), "add"],
        capture_output=True,
        text=True,
        env=tq_env,
        timeout=60,
        check=False,
    )
    assert "Traceback" not in result.stderr
    assert result.returncode == 1
    assert result.stderr == "Title: \ntq: A title is required.\n"
    assert result.stdout == ""
    assert not database_path(data_home).exists()


# --- due times (built from the real clock) ---------------------------------


def test_relative_due_times(tq, data_home: Path) -> None:
    before = utc_now()
    assert tq("add", "soon", "--due", "+2h").returncode == 0
    assert tq("add", "later", "--due", "+1d").returncode == 0
    after = utc_now()

    soon, later = [
        datetime.fromtimestamp(row["due_utc"], tz=UTC) for row in stored_tasks(data_home)
    ]
    assert before + timedelta(hours=2) - timedelta(seconds=1) <= soon <= after + timedelta(hours=2)
    assert before + timedelta(days=1) - timedelta(seconds=1) <= later <= after + timedelta(days=1)


def test_time_of_day_a_few_minutes_ahead_means_the_next_occurrence(tq, data_home: Path) -> None:
    target = utc_now() + timedelta(minutes=5)
    result = tq("add", "stand-up", "--due", target.strftime("%H:%M"))
    assert result.returncode == 0
    expected = target.replace(second=0, microsecond=0)
    (row,) = stored_tasks(data_home)
    assert datetime.fromtimestamp(row["due_utc"], tz=UTC) == expected


def test_a_relative_xdg_data_home_is_ignored_and_the_home_folder_is_used(
    tq_executable: Path, tmp_path: Path
) -> None:
    home = tmp_path / "e2e-home"
    work = tmp_path / "e2e-work"
    home.mkdir()
    work.mkdir()
    # Never reach the real data: HOME and the working folder are both temporary.
    assert home.resolve().is_relative_to(tmp_path.resolve())
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "XDG_DATA_HOME": "data", "TZ": "UTC"}
    result = subprocess.run(
        [str(tq_executable), "add", "first task"],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == "added #1  first task\n"
    assert [row["title"] for row in stored_tasks(home / ".local" / "share")] == ["first task"]
    assert not (work / "data").exists()


# --- durability ------------------------------------------------------------


def test_commands_killed_at_random_moments_never_corrupt_the_database(
    tq_executable: Path, tq_env: dict[str, str], tq, data_home: Path
) -> None:
    generator = random.Random(1234)  # fixed seed: same schedule every run
    for number in range(25):
        process = subprocess.Popen(
            [str(tq_executable), "add", f"victim {number}", "--due", "+1h"],
            env=tq_env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        time.sleep(generator.choice([0.0, 0.005, 0.01, 0.02, 0.04, 0.08]))
        process.kill()
        process.wait()

    result = tq("add", "survivor")
    assert result.returncode == 0, result.stderr

    connection = sqlite3.connect(database_path(data_home))
    try:
        assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    finally:
        connection.close()
    rows = stored_tasks(data_home)
    assert rows[-1]["title"] == "survivor"
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids))
    for row in rows:
        assert row["title"].strip()  # no half-written task
        assert row["created_utc"] is not None
