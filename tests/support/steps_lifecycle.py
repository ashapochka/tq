"""Gherkin steps for task completion, removal and the list views."""

import itertools
import re

from pytest_bdd import given, parsers, then, when

from qa_lib.old_database import EARLIER_TITLES, build_version_2_database
from support import crash_writer
from support.world import World

# --- Given -------------------------------------------------------------------


@given(parsers.re(r"the user has run `(?P<command>[^`]+)`$"))
def _given_user_has_run(world: World, command: str) -> None:
    assert world.run_command_line(command) == 0, world.stderr


@given(
    parsers.re(
        r"a task database created before completion and removal existed that contains two tasks$"
    )
)
def _given_version_2_database(world: World) -> None:
    build_version_2_database(world.db_path)


# --- When --------------------------------------------------------------------


@when(parsers.re(r"the user then runs `(?P<command>[^`]+)`$"))
def _when_user_then_runs(world: World, command: str) -> None:
    world.run_command_line(command)


@when(parsers.re(r"`tq list` is interrupted while it opens that database for the first time$"))
def _when_list_interrupted_while_opening(world: World) -> None:
    crash_writer.kill_migration_midway()


# --- Then: running a read command and checking its output --------------------


def _lines(world: World) -> list[str]:
    return world.stdout.splitlines()


@then(parsers.re(r"`(?P<command>tq [^`]+)` prints `(?P<text>[^`]+)`$"))
def _then_command_prints_text(world: World, command: str, text: str) -> None:
    assert world.run_command_line(command) == 0, world.stderr
    assert world.stdout.strip() == text


@then(parsers.re(r"`(?P<command>tq [^`]+)` prints the line `(?P<line>[^`]+)`$"))
def _then_command_prints_line(world: World, command: str, line: str) -> None:
    assert world.run_command_line(command) == 0, world.stderr
    assert line in _lines(world), f"{line!r} not in {_lines(world)!r}"


@then(
    parsers.re(r"`(?P<command>tq [^`]+)` prints the lines `(?P<one>[^`]+)` and `(?P<two>[^`]+)`$")
)
def _then_command_prints_two_lines(world: World, command: str, one: str, two: str) -> None:
    assert world.run_command_line(command) == 0, world.stderr
    assert [one, two] == [line for line in _lines(world) if line in (one, two)]


@then(parsers.re(r"`tq done 1` marks the first task done$"))
def _then_done_marks_first(world: World) -> None:
    assert world.run(["done", "1"]) == 0, world.stderr
    assert f"done #1  {EARLIER_TITLES[0]}" in _lines(world)


# --- Then: what the last command printed -------------------------------------


@then(parsers.re(r"the command prints the lines `(?P<one>[^`]+)` and `(?P<two>[^`]+)`$"))
def _then_prints_two_lines(world: World, one: str, two: str) -> None:
    assert one in _lines(world), _lines(world)
    assert two in _lines(world), _lines(world)


@then(parsers.re(r"the command prints the line `(?P<line>[^`]+)` and exits with status 0$"))
def _then_prints_line_and_succeeds(world: World, line: str) -> None:
    assert world.exit_code == 0, world.stderr
    assert line in _lines(world), f"{line!r} not in {_lines(world)!r}"


@then(parsers.re(r"standard output holds exactly the line `(?P<line>[^`]+)`$"))
def _then_stdout_is_exactly_line(world: World, line: str) -> None:
    assert world.stdout == line + "\n", world.stdout


@then(
    parsers.re(
        r"the command prints the line `(?P<first>[^`]+)` and then the line `(?P<second>[^`]+)`$"
    )
)
def _then_prints_two_lines_in_order(world: World, first: str, second: str) -> None:
    # Adjacent lines: a command that shows tasks and asks first prints other lines around them.
    lines = _lines(world)
    if "for good? [y/N]" in world.stderr:  # purge's list is part of its question, on stderr
        lines = [*lines, *world.stderr.splitlines()]
    assert (first, second) in itertools.pairwise(lines), lines


@then(parsers.re(r"the command prints a usage error and exits with status 2$"))
def _then_usage_error_status_2(world: World) -> None:
    assert world.exit_code == 2, world.stderr
    assert "usage" in world.stderr.lower(), world.stderr


@then(parsers.re(r"the command prints a line starting `(?P<start>[^`]+)`$"))
def _then_prints_line_starting(world: World, start: str) -> None:
    assert any(line.startswith(start) for line in _lines(world)), _lines(world)


@then(parsers.re(r"the command prints a line for each of the two earlier tasks$"))
def _then_prints_earlier_tasks(world: World) -> None:
    assert world.exit_code == 0, world.stderr
    for title in EARLIER_TITLES:
        assert any(line.endswith(title) for line in _lines(world)), _lines(world)


# --- Then: refusals ----------------------------------------------------------


@then(
    parsers.re(
        r"the command prints an error saying there is no task #(?P<number>\d+) "
        r"and exits with status 1$"
    )
)
def _then_no_such_task(world: World, number: str) -> None:
    assert world.exit_code == 1, world.stderr
    assert re.search(rf"no task #{number}\b", world.stderr, re.IGNORECASE), world.stderr


@then(
    parsers.re(
        r"the command prints an error saying task #(?P<number>\d+) is in the bin and to "
        r"restore it first, and exits with status 1$"
    )
)
def _then_task_in_bin(world: World, number: str) -> None:
    assert world.exit_code == 1, world.stderr
    assert re.search(rf"task #{number} is in the bin", world.stderr, re.IGNORECASE), world.stderr
    assert "restore" in world.stderr, world.stderr


@then(
    parsers.re(
        r"the command prints an error saying at most 1000 task IDs can be given at once "
        r"and exits with status 1$"
    )
)
def _then_too_many_ids_status_1(world: World) -> None:
    assert world.exit_code == 1, world.stderr
    lines = world.stderr.splitlines()
    assert len(lines) == 1, world.stderr
    assert lines[0].startswith("tq: "), world.stderr
    assert "Traceback" not in world.stderr, world.stderr
    assert re.search(r"at most 1000 task IDs", world.stderr, re.IGNORECASE), world.stderr
