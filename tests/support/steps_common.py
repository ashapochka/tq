"""Gherkin steps shared by every feature: the world, the clock, running commands."""

import re
import time
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, then, when

from support.world import World, set_time_zone

# A throwaway name under the Windows mount. A correct tq refuses it before creating anything.
WINDOWS_MOUNT_LOCATION = "/mnt/c/tq-test-data-must-never-be-created"


@pytest.fixture
def world(data_home: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[World]:
    """A fresh world per scenario, with the time zone fixed to UTC."""
    set_time_zone(monkeypatch, "UTC")
    yield World(data_home=data_home)
    monkeypatch.undo()
    time.tzset()


# --- Given -----------------------------------------------------------------


@given(parsers.re(r"the local time is (?P<hour>\d{2}):(?P<minute>\d{2})$"))
def _given_local_time(world: World, hour: str, minute: str) -> None:
    world.wall_clock = world.wall_clock.replace(hour=int(hour), minute=int(minute))


@given(parsers.re(r"the local time zone is UTC\+03:00$"))
def _given_time_zone(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    # POSIX zone names have inverted signs: Etc/GMT-3 is UTC+03:00.
    set_time_zone(monkeypatch, "Etc/GMT-3")


@given(parsers.re(r"the data location is under `/mnt/c`$"))
def _given_data_location_on_windows_mount(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    """Point the data home under ``/mnt/c``; a correct ``tq`` refuses it before any disk access."""
    location = Path(WINDOWS_MOUNT_LOCATION)
    assert not location.exists(), f"{location} exists; the scenario needs it to be absent"
    monkeypatch.setenv("XDG_DATA_HOME", str(location))


@given(parsers.re(r"the data location does not exist yet$"))
def _given_no_data_location(world: World) -> None:
    assert not (world.data_home / world.settings.data_directory).exists()


# --- When ------------------------------------------------------------------


@when(parsers.re(r"the local time zone changes to UTC\+01:00$"))
def _when_time_zone_changes(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    set_time_zone(monkeypatch, "Etc/GMT-1")  # POSIX sign inversion: Etc/GMT-1 is UTC+01:00


@when(parsers.re(r"the user runs `(?P<command>[^`]+)`$"))
def _when_user_runs(world: World, command: str) -> None:
    world.run_command_line(command)


@when(
    parsers.re(
        r"the user runs `(?P<command>[^`]+)` and enters `(?P<line>[^`]+)` at the Title prompt$"
    )
)
def _when_user_enters_title(world: World, command: str, line: str) -> None:
    world.run_command_line(command, stdin_text=line + "\n")


@when(
    parsers.re(r"the user runs `(?P<command>[^`]+)` and submits an empty line at the Title prompt$")
)
def _when_user_submits_empty_title(world: World, command: str) -> None:
    world.run_command_line(command, stdin_text="\n")


# --- Then: exit status and messages ----------------------------------------


@then(parsers.re(r"the command exits with status 0$"))
def _then_exit_zero(world: World) -> None:
    assert world.exit_code == 0, world.stderr


@then(
    parsers.re(
        r"the command prints an error telling the user to set `XDG_DATA_HOME` to a folder on "
        r"the Linux filesystem and exits with a non-zero status$"
    )
)
def _then_asks_for_linux_location(world: World) -> None:
    assert world.exit_code not in (None, 0)
    assert "XDG_DATA_HOME" in world.stderr, world.stderr
    assert "Linux filesystem" in world.stderr, world.stderr


@then(parsers.re(r"nothing is created at that location$"))
def _then_nothing_created_at_location(world: World) -> None:
    assert not Path(WINDOWS_MOUNT_LOCATION).exists()


@then(parsers.re(r"the command exits with a non-zero status$"))
def _then_exit_nonzero(world: World) -> None:
    assert world.exit_code not in (None, 0)


@then(parsers.re(r"the command does not report an error$"))
def _then_no_error(world: World) -> None:
    assert world.exit_code == 0
    assert world.stderr == ""


@then(parsers.re(r"the command prints an error saying a title is required$"))
def _then_title_required(world: World) -> None:
    assert re.search(r"title.*required|required.*title", world.stderr, re.IGNORECASE)


@then(parsers.re(r"the command prints an error saying the due time must be in the future$"))
def _then_must_be_future(world: World) -> None:
    assert "future" in world.stderr.lower()


@then(parsers.re(r"the command prints an error saying the due time is in the past$"))
def _then_in_past(world: World) -> None:
    assert "past" in world.stderr.lower()


@then(parsers.re(r"the command prints an error listing the accepted due formats$"))
def _then_lists_formats(world: World) -> None:
    for form in ("YYYY-MM-DD HH:MM", "+30m", "HH:MM"):
        assert form in world.stderr, f"{form!r} missing from: {world.stderr!r}"


def local_epoch(moment: datetime) -> int:
    """Epoch seconds of a naive local wall-clock time, in the current time zone."""
    return int(moment.astimezone().timestamp())
