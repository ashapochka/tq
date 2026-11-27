"""End-to-end: the installed ``tq`` and the command line rules of the add-and-due settlement.

``tq --version``, ``tq`` alone, a task ID of thousands of digits through the real argument
path, an unknown ``TZ`` read by the real C library, and ``add`` whose reader has gone away.
"""

import os
import subprocess
from collections.abc import Callable
from pathlib import Path

from support.configuration import configured_settings

LONG_ID = "1234567890" * 440  # 4400 digits
WARNING = (
    "tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; "
    "times are read and shown in UTC.\n"
)

Run = Callable[..., subprocess.CompletedProcess[str]]


def test_version_prints_the_configured_version(tq: Run) -> None:
    settings = configured_settings()
    result = tq("--version")
    assert result.returncode == 0
    assert result.stdout == f"{settings.command} {settings.version}\n"
    assert result.stderr == ""


def test_tq_alone_prints_the_help_on_standard_error_and_exits_two(tq: Run) -> None:
    help_text = tq("--help").stdout
    result = tq()
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr == help_text
    assert "--version" in result.stderr
    for command in ("add", "list", "done", "rm", "restore", "when"):
        assert f"  {command} " in result.stderr


def test_an_id_of_thousands_of_digits_is_an_unknown_id(tq: Run) -> None:
    assert tq("add", "first").returncode == 0
    for command in ("done", "rm", "restore"):
        result = tq(command, "1", LONG_ID)
        assert result.returncode == 1, (command, result.stderr[:200])
        assert result.stderr == f"tq: There is no task #{LONG_ID}.\n"
    assert tq("list").stdout == "#1  -  -  first\n"


def test_an_unknown_time_zone_is_warned_about_and_read_as_utc(
    tq: Run, tq_env: dict[str, str]
) -> None:
    result = tq("when", "2030-06-05 09:00", env={**tq_env, "TZ": "Nowhere/Land"})
    assert result.returncode == 0
    assert result.stderr == WARNING
    assert result.stdout == "Wed 5 Jun 2030 09:00\n"


def test_an_offset_rule_is_not_warned_about(tq: Run, tq_env: dict[str, str]) -> None:
    result = tq("when", "2030-06-05 09:00", env={**tq_env, "TZ": "UTC-3"})
    assert result.returncode == 0
    assert result.stderr == ""
    assert result.stdout == "Wed 5 Jun 2030 09:00\n"


def _run_into_a_closed_pipe(
    tq_executable: Path, tq_env: dict[str, str], *args: str, stdin: str = ""
) -> subprocess.CompletedProcess[str]:
    """Run ``tq`` with its standard output on a pipe that nobody reads."""
    read_end, write_end = os.pipe()
    os.close(read_end)
    try:
        return subprocess.run(
            [str(tq_executable), *args],
            input=stdin,
            stdout=write_end,
            stderr=subprocess.PIPE,
            text=True,
            env=tq_env,
            timeout=60,
            check=False,
        )
    finally:
        os.close(write_end)


def test_add_whose_reader_has_gone_away_stores_the_task_and_ends_quietly(
    tq: Run, tq_executable: Path, tq_env: dict[str, str]
) -> None:
    result = _run_into_a_closed_pipe(tq_executable, tq_env, "add", "some", "title")
    assert result.returncode == 141
    assert result.stderr == ""
    assert tq("list").stdout == "#1  -  -  some title\n"


def test_add_whose_reader_has_gone_away_before_the_title_is_asked_for_stores_nothing(
    tq: Run, tq_executable: Path, tq_env: dict[str, str]
) -> None:
    result = _run_into_a_closed_pipe(tq_executable, tq_env, "add", stdin="call mom\n")
    assert result.returncode == 141
    assert result.stderr == ""
    assert tq("list").stdout == "No tasks.\n"
