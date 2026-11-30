"""End-to-end tests: the installed ``tq`` command, a real clock, real processes."""

import os
import random
import sqlite3
import subprocess
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest


def stored(data_home: Path) -> list[sqlite3.Row]:
    path = data_home / "tq" / "tq.db"
    if not path.exists():
        return []
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


def utc_now() -> datetime:
    return datetime.now(UTC)


def _shown_date(iso_day: str) -> str:
    """How the confirmation writes a date: weekday, day, month, and the year if not this year."""
    day = datetime.fromisoformat(iso_day)
    year = f" {day.year}" if day.year != utc_now().year else ""
    return f"{day:%a} {day.day} {day:%b}{year}"


# --- titles ----------------------------------------------------------------


def test_add_with_unquoted_words(tq, data_home: Path) -> None:
    result = tq("add", "write", "report")
    assert result.returncode == 0
    assert result.stdout == "added #1  write report\n"
    assert result.stderr == ""
    assert [row["title"] for row in stored(data_home)] == ["write report"]


def test_add_with_one_quoted_argument_containing_an_apostrophe(tq, data_home: Path) -> None:
    assert tq("add", "don't forget milk").returncode == 0
    assert [row["title"] for row in stored(data_home)] == ["don't forget milk"]


def test_title_prompt_reads_the_line_as_typed(tq, data_home: Path) -> None:
    result = tq("add", stdin="call mom & dad\n")
    assert result.returncode == 0
    assert "Title:" in result.stdout
    assert [row["title"] for row in stored(data_home)] == ["call mom & dad"]


def test_empty_title_at_the_prompt_is_refused(tq, data_home: Path) -> None:
    result = tq("add", stdin="\n")
    assert result.returncode == 1
    assert result.stderr == "tq: A title is required.\n"
    assert stored(data_home) == []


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
    assert result.stderr == "tq: A title is required.\n"
    assert result.stdout == "Title: "
    assert stored(data_home) == []


# --- due times (built from the real clock) ---------------------------------


def test_relative_due_times(tq, data_home: Path) -> None:
    before = utc_now()
    assert tq("add", "soon", "--due", "+2h").returncode == 0
    assert tq("add", "later", "--due", "+1d").returncode == 0
    after = utc_now()

    soon, later = [datetime.fromtimestamp(row["due_utc"], tz=UTC) for row in stored(data_home)]
    assert before + timedelta(hours=2) - timedelta(seconds=1) <= soon <= after + timedelta(hours=2)
    assert before + timedelta(days=1) - timedelta(seconds=1) <= later <= after + timedelta(days=1)


def test_absolute_due_time_tomorrow_at_nine(tq, data_home: Path) -> None:
    tomorrow = (utc_now() + timedelta(days=1)).strftime("%Y-%m-%d")
    result = tq("add", "report", "--due", f"{tomorrow} 09:00")
    assert result.returncode == 0
    shown = _shown_date(tomorrow)
    assert result.stdout == f"added #1  report  (due {shown} 09:00)\n"
    (row,) = stored(data_home)
    assert row["due_utc"] == int(datetime.fromisoformat(f"{tomorrow}T09:00:00+00:00").timestamp())


def test_time_of_day_a_few_minutes_ahead_means_the_next_occurrence(tq, data_home: Path) -> None:
    target = utc_now() + timedelta(minutes=5)
    result = tq("add", "stand-up", "--due", target.strftime("%H:%M"))
    assert result.returncode == 0
    expected = target.replace(second=0, microsecond=0)
    (row,) = stored(data_home)
    assert datetime.fromtimestamp(row["due_utc"], tz=UTC) == expected


def test_time_of_day_a_few_minutes_ago_means_tomorrow(tq, data_home: Path) -> None:
    target = utc_now() - timedelta(minutes=5)
    assert tq("add", "stand-up", "--due", target.strftime("%H:%M")).returncode == 0
    expected = target.replace(second=0, microsecond=0) + timedelta(days=1)
    (row,) = stored(data_home)
    assert datetime.fromtimestamp(row["due_utc"], tz=UTC) == expected


def test_due_time_is_shown_in_the_local_time_zone(tq, tq_env: dict[str, str]) -> None:
    result = tq("add", "x", "--due", "2099-01-01 09:00", env={**tq_env, "TZ": "Etc/GMT-3"})
    assert result.stdout == "added #1  x  (due Thu 1 Jan 2099 09:00)\n"


# --- refusals --------------------------------------------------------------


@pytest.mark.parametrize(
    ("due", "fragment"),
    [
        ("2020-01-01 09:00", "past"),
        ("+0m", "future"),
        ("tomorrow at 9", "YYYY-MM-DD HH:MM"),
        ("2026-13-45 25:99", "not a real"),
    ],
)
def test_bad_due_times_are_refused_with_one_line_and_nothing_stored(
    due: str, fragment: str, tq, data_home: Path
) -> None:
    result = tq("add", "x", "--due", due)
    assert result.returncode == 1
    assert result.stdout == ""
    assert len(result.stderr.splitlines()) == 1
    assert result.stderr.startswith("tq: ")
    assert fragment in result.stderr
    assert stored(data_home) == []


def test_a_data_directory_under_mnt_is_refused(tq, tq_env: dict[str, str]) -> None:
    result = tq("add", "x", env={**tq_env, "XDG_DATA_HOME": "/mnt/tq-test-nonexistent"})
    assert result.returncode == 1
    assert "/mnt" in result.stderr
    assert not Path("/mnt/tq-test-nonexistent").exists()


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
    assert [row["title"] for row in stored(home / ".local" / "share")] == ["first task"]
    assert not (work / "data").exists()


def test_usage_errors_exit_two(tq) -> None:
    assert tq().returncode == 2
    assert tq("remove", "1").returncode == 2
    assert tq("add", "x", "--due").returncode == 2


def test_help_exits_zero(tq) -> None:
    result = tq("--help")
    assert result.returncode == 0
    assert "add" in result.stdout


# --- durability ------------------------------------------------------------


def test_two_commands_at_the_same_time_both_succeed(
    tq_executable: Path, tq_env: dict[str, str], data_home: Path
) -> None:
    processes = [
        subprocess.Popen(
            [str(tq_executable), "add", f"task {n}"],
            env=tq_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for n in (1, 2, 3, 4)
    ]
    outputs = [process.communicate(timeout=60) for process in processes]
    assert [process.returncode for process in processes] == [0, 0, 0, 0], outputs
    ids = [row["id"] for row in stored(data_home)]
    assert len(ids) == 4
    assert len(set(ids)) == 4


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

    path = data_home / "tq" / "tq.db"
    connection = sqlite3.connect(path)
    try:
        assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    finally:
        connection.close()
    rows = stored(data_home)
    assert rows[-1]["title"] == "survivor"
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids))
    for row in rows:
        assert row["title"].strip()  # no half-written task
        assert row["created_utc"] is not None
