"""Tests of the failure rules of group 4 through ``cli.main``.

Mistakes in an ``add`` command come before the database is opened, and an unknown ``TZ`` is
warned about first, before anything else, with the command's own exit status.
"""

import io
import time
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq import cli
from tq.storage.environment import Environment
from tq.storage.paths import database_path

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()
NOT_A_DATABASE = b"These are my notes, not a database.\n"
WARNING = (
    "tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; "
    "times are read and shown in UTC.\n"
)


class Result:
    def __init__(self, code: int, out: str, err: str) -> None:
        self.code, self.out, self.err = code, out, err


@pytest.fixture
def run(capsys: pytest.CaptureFixture[str]):
    def _run(*argv: str, stdin: str = "") -> Result:
        code = cli.main(list(argv), io.StringIO(stdin), NOW, SETTINGS)
        captured = capsys.readouterr()
        return Result(code, captured.out, captured.err)

    return _run


@pytest.fixture
def set_tz(monkeypatch: pytest.MonkeyPatch) -> Iterator[Callable[[str], None]]:
    """Set ``TZ`` for the test and make the C library notice; put both back afterwards."""

    def _set(value: str) -> None:
        monkeypatch.setenv("TZ", value)
        time.tzset()

    yield _set
    monkeypatch.undo()
    time.tzset()


def unusable_path() -> Path:
    return database_path(Environment.of_this_process(), SETTINGS)


@pytest.fixture
def unusable_database() -> None:
    path = unusable_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(NOT_A_DATABASE)


# --- input before the database -----------------------------------------------------


@pytest.mark.parametrize(
    ("argv", "stdin", "fragments"),
    [
        (["add", "   "], "", ["title is required"]),
        (["add", "call", "--due", "blah"], "", ["YYYY-MM-DD HH:MM", "+30m"]),
        (["add", "call", "-p", "urgent"], "", ["high", "medium", "low"]),
        (["add"], "\n", ["title is required"]),
        (["add", "\t\x01"], "", ["title is required"]),
        (["add", "   ", "-p", "urgent", "--due", "blah"], "", ["title is required"]),
        (["add", "call", "-p", "urgent", "--due", "blah"], "", ["Unknown priority"]),
        (["add", "call", "--due", "2020-01-01 09:00"], "", ["past"]),
    ],
)
def test_a_mistake_in_add_is_reported_although_the_database_is_unusable(
    argv: list[str], stdin: str, fragments: list[str], run, unusable_database: None
) -> None:
    result = run(*argv, stdin=stdin)
    assert result.code == 1
    assert len(result.err.splitlines()) == 1
    assert result.err.startswith("tq: ")
    assert "not a tq task database" not in result.err
    for fragment in fragments:
        assert fragment in result.err
    assert unusable_path().read_bytes() == NOT_A_DATABASE


def test_a_good_add_still_reports_an_unusable_database(run, unusable_database: None) -> None:
    result = run("add", "call dentist")
    assert result.code == 1
    assert "not a tq task database" in result.err
    assert unusable_path().read_bytes() == NOT_A_DATABASE


def test_a_title_typed_at_the_prompt_with_a_control_character_is_stored_clean(run) -> None:
    assert run("add", stdin="x\x01y\n").code == 0
    assert run("list").out == "#1  -  -  x y\n"


# --- the unknown time zone -----------------------------------------------------------


def test_an_unknown_tz_is_warned_about_and_times_are_read_and_shown_in_utc(
    run, set_tz: Callable[[str], None]
) -> None:
    set_tz("Nowhere/Land")
    result = run("when", "2026-11-25 09:00")
    assert result.code == 0
    assert result.err == WARNING
    assert result.out == "Wed 25 Nov 09:00\n"


def test_the_warning_comes_before_anything_else_and_the_exit_status_is_the_commands(
    run, set_tz: Callable[[str], None]
) -> None:
    set_tz("Nowhere/Land")
    refused = run("when", "blah")
    assert refused.code == 1
    assert refused.err.startswith(WARNING)
    assert refused.err.count("\n") == 2
    assert refused.err.splitlines()[1].startswith("tq: Unrecognized due time 'blah'")
    misused = run("when", "--nope")
    assert misused.code == 2
    assert misused.err.startswith(WARNING)
    assert "usage: tq when" in misused.err


def test_the_warning_is_printed_for_every_command(run, set_tz: Callable[[str], None]) -> None:
    set_tz("Nowhere/Land")
    for argv in (["list"], ["add", "call"], ["--help"], []):
        assert run(*argv).err.startswith(WARNING), argv


@pytest.mark.parametrize("zone", ["UTC", "Europe/Berlin", "EST5EDT", "UTC-3", "<+03>-3", ""])
def test_a_known_zone_or_an_offset_rule_is_not_warned_about(
    zone: str, run, set_tz: Callable[[str], None]
) -> None:
    set_tz(zone)
    result = run("when", "+1h")
    assert result.code == 0
    assert result.err == ""


def test_an_unset_tz_is_not_warned_about(
    run, set_tz: Callable[[str], None], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("TZ", raising=False)  # set_tz puts TZ and the C library back afterwards
    time.tzset()
    result = run("when", "+1h")
    assert result.code == 0
    assert result.err == ""


def test_an_offset_rule_shows_times_in_that_offset(run, set_tz: Callable[[str], None]) -> None:
    set_tz("UTC-3")  # three hours ahead of UTC
    assert run("when", "+1h").out == "Tue 24 Nov 12:00\n"
