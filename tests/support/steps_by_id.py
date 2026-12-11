"""Steps for the task ID form (task-show, task-rescheduling) that no other module has."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from pytest_bdd import given, parsers, then, when

from support.command_run import CommandRun
from support.world import World
from support.write_lock import take_write_lock

if TYPE_CHECKING:  # steps_failures loads after this module, so it is not imported at run time
    from support.steps_failures import Surroundings


# --- Given -------------------------------------------------------------------


@given(
    parsers.re(
        r"another program holds a write lock on the task database, has marked task "
        r"(?P<number>\d+) done but not yet saved it, and keeps the lock for longer than "
        r"five seconds$"
    )
)
def _given_lock_with_unsaved_done(world: World, surroundings: Surroundings, number: str) -> None:
    lock = take_write_lock(world)
    surroundings.lock = lock
    lock.execute("UPDATE tasks SET completed_utc = 1 WHERE id = ?", (int(number),))


@given(parsers.re(r"the user has run (?P<commands>`[^`]+`(?:, then `[^`]+`)+)$"))
@given(parsers.re(r"the user has added (?P<commands>`[^`]+`(?:, then `[^`]+`)+)$"))
@given(parsers.re(r"the user has run (?P<commands>`[^`]+`(?: and `[^`]+`)+)$"))
def _given_ran_commands_in_turn(world: World, commands: str) -> None:
    for command in re.findall(r"`([^`]+)`", commands):
        assert world.run_command_line(command) == 0, world.stderr


# --- When --------------------------------------------------------------------


@when(
    parsers.re(
        r"the user runs `tq` with the (?P<count>\d+) IDs 1 to (?P=count)"
        r"(?P<again>, and then the same followed by `--due \+1h`)?$"
    ),
    target_fixture="each_command",
)
def _when_run_with_many_ids(world: World, count: str, again: str | None) -> list[CommandRun]:
    ids = [str(number) for number in range(1, int(count) + 1)]
    variants = [ids, [*ids, "--due", "+1h"]] if again else [ids]
    runs: list[CommandRun] = []
    for words in variants:
        code = world.run(words)
        runs.append(CommandRun(words, code, world.stdout, world.stderr))
    return runs


@when(parsers.re(r"the user runs `tq` with the ID (?P<number>\d+) given (?P<count>\d+) times$"))
def _when_run_with_repeated_id(world: World, number: str, count: str) -> None:
    world.run([number] * int(count))


# --- Then --------------------------------------------------------------------


@then(
    parsers.re(
        r"standard output is the line `(?P<first>[^`]+)` followed by the line `(?P<second>[^`]+)`$"
    )
)
def _then_stdout_is_two_lines(world: World, first: str, second: str) -> None:
    assert world.stdout == f"{first}\n{second}\n", world.stdout


@then(
    parsers.re(
        r"standard error ends with the line `(?P<first>[^`]+)` followed by the line "
        r"`(?P<second>[^`]+)`$"
    )
)
def _then_stderr_ends_with_two_lines(world: World, first: str, second: str) -> None:
    assert world.stderr.splitlines()[-2:] == [first, second], world.stderr


@then(
    parsers.re(
        r"the last line of standard error of each is the usage error naming the word, "
        r"`(?P<first>[^`]+)` and `(?P<second>[^`]+)`$"
    )
)
def _then_each_last_line_is_usage_error(
    each_command: list[CommandRun], first: str, second: str
) -> None:
    assert [run.stderr.splitlines()[-1] for run in each_command] == [first, second], each_command


@then(parsers.re(r"standard output holds no line with `(?P<text>[^`]+)`$"))
def _then_stdout_has_no_line_with(world: World, text: str) -> None:
    assert world.stdout.strip(), "the command should have printed its help"
    assert not any(text in line for line in world.stdout.splitlines()), world.stdout


@then(parsers.re(r"`(?P<command>tq [^`]+)` prints exactly the line `(?P<line>[^`]+)`$"))
def _then_command_prints_exactly_line(world: World, command: str, line: str) -> None:
    assert world.run_command_line(command) == 0, world.stderr
    assert world.stdout == line + "\n", world.stdout


@then(parsers.re(r"`(?P<command>tq [^`]+)` prints a line starting `(?P<start>[^`]+)`$"))
def _then_command_prints_line_starting(world: World, command: str, start: str) -> None:
    assert world.run_command_line(command) == 0, world.stderr
    assert any(line.startswith(start) for line in world.stdout.splitlines()), world.stdout


@then(
    parsers.re(r"they print the lines (?P<lines>`[^`]+`(?:, `[^`]+`)* and `[^`]+`) respectively$")
)
def _then_each_prints_its_line(each_command: list[CommandRun], lines: str) -> None:
    expected = re.findall(r"`([^`]+)`", lines)
    assert len(expected) == len(each_command)
    for run, line in zip(each_command, expected, strict=True):
        assert run.code == 0, run
        assert run.stdout == line + "\n", run


@then(parsers.re(r"each prints the line `(?P<line>[^`]+)`$"))
def _then_each_prints_line(each_command: list[CommandRun], line: str) -> None:
    for run in each_command:
        assert run.code == 0, run
        assert run.stdout == line + "\n", run


@then(parsers.re(r"each (?:command )?prints a usage error and exits with status 2$"))
def _then_each_usage_error(each_command: list[CommandRun]) -> None:
    for run in each_command:
        assert run.code == 2, run
        # A command name (add, dup) has its own parser; a task ID uses the top-level one.
        name = next(word for word in run.words if word != "tq")
        prefix = "usage: tq" + (f" {name}" if name.isalpha() else "")
        assert run.stderr.startswith(prefix), run
        assert run.stdout == "", run


@then(
    parsers.re(
        r"each prints an error saying at most 1000 task IDs can be given at once and exits "
        r"with status 1$"
    )
)
def _then_each_too_many_ids(each_command: list[CommandRun]) -> None:
    for run in each_command:
        assert run.code == 1, run
        lines = run.stderr.splitlines()
        assert len(lines) == 1, run
        assert lines[0].startswith("tq: "), run
        assert "at most 1000 task ids" in run.stderr.lower(), run


@then(parsers.re(r"the command prints (?P<count>\d+) lines$"))
def _then_prints_lines(world: World, count: str) -> None:
    assert len(world.stdout.splitlines()) == int(count), world.stderr


@then(
    parsers.re(
        r"the command prints an error saying the due time is in the past and exits with status 1$"
    )
)
def _then_past_status_1(world: World) -> None:
    assert world.exit_code == 1, world.stderr
    assert "past" in world.stderr.lower(), world.stderr
