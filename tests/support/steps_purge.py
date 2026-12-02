"""Gherkin steps for ``purge``: a terminal that answers, and what the command asks."""

from __future__ import annotations

import re
import shlex
from typing import TYPE_CHECKING

from pytest_bdd import parsers, then, when

from support.world import TerminalInput, World

if TYPE_CHECKING:  # steps_failures loads after this module, so it is not imported at run time
    from support.steps_failures import Surroundings

_PURGE = r"the user runs `(?P<command>tq purge[^`]*)`"


def _purge_argv(command: str) -> list[str]:
    words = shlex.split(command)
    assert words[:2] == ["tq", "purge"], command
    return words[1:]


# --- When --------------------------------------------------------------------


@when(parsers.re(_PURGE + r" at a terminal and answers `(?P<answer>[^`]*)`$"))
def _when_answers(world: World, command: str, answer: str) -> None:
    world.run(_purge_argv(command), stdin=TerminalInput(answer))


@when(
    parsers.re(
        _PURGE + r" at a terminal, types `(?P<answer>[^`]*)` and ends the input without a "
        r"line end$"
    )
)
def _when_types_and_ends_input(world: World, command: str, answer: str) -> None:
    world.run(_purge_argv(command), stdin=TerminalInput(answer, no_line_end=True))


@when(parsers.re(_PURGE + r" at a terminal and answers with an empty line$"))
def _when_answers_empty(world: World, command: str) -> None:
    world.run(_purge_argv(command), stdin=TerminalInput(""))


@when(parsers.re(_PURGE + r" at a terminal and ends the input without answering$"))
def _when_ends_input(world: World, command: str) -> None:
    world.run(_purge_argv(command), stdin=TerminalInput(at_end=True))


@when(parsers.re(_PURGE + r" at a terminal and presses Ctrl-C at the question$"))
def _when_ctrl_c(world: World, command: str) -> None:
    world.run(_purge_argv(command), stdin=TerminalInput(interrupt=True))


@when(
    parsers.re(
        _PURGE + r" at a terminal while the lock is still held, and answers `(?P<answer>[^`]*)`$"
    )
)
def _when_answers_while_locked(world: World, command: str, answer: str) -> None:
    world.run(_purge_argv(command), stdin=TerminalInput(answer))


@when(parsers.re(_PURGE + r" at a terminal$"))
def _when_at_terminal(world: World, command: str) -> None:
    world.run(_purge_argv(command), stdin=TerminalInput(at_end=True))


@when(parsers.re(_PURGE + r" with standard input that is not a terminal$"))
def _when_no_terminal(world: World, command: str) -> None:
    world.run(_purge_argv(command))


@when(
    parsers.re(
        _PURGE + r" at a terminal, `(?P<other>tq [^`]+)` runs in another terminal before the "
        r"answer, and the user answers `(?P<answer>[^`]*)`$"
    )
)
def _when_other_command_before_answer(world: World, command: str, other: str, answer: str) -> None:
    stdin = TerminalInput(answer, before_answer=lambda: world.run_aside(other))
    world.run(_purge_argv(command), stdin=stdin)


# --- Then --------------------------------------------------------------------


@then(
    parsers.re(
        r"the command prints an error saying task #(?P<number>\d+) is not in the bin and to "
        r"remove it first, and exits with a non-zero status$"
    )
)
def _then_not_in_bin(world: World, number: str) -> None:
    assert world.exit_code not in (None, 0)
    assert f"Task #{number} is not in the bin" in world.stderr, world.stderr
    assert "remove it first" in world.stderr, world.stderr


@then(parsers.re(r"the command asks `(?P<text>[^`]+)`(?: on standard error)?$"))
def _then_asks(world: World, text: str) -> None:
    lines = world.stderr.splitlines()
    assert any(line.startswith(text + " ") for line in lines), lines
    assert "for good?" not in world.stdout, world.stdout


@then(parsers.re(r"the command asks nothing$"))
def _then_asks_nothing(world: World) -> None:
    assert world.stdout != "", "the command should have printed something"
    assert "for good?" not in world.stdout, world.stdout
    assert "for good?" not in world.stderr, world.stderr


@then(
    parsers.re(r"standard error is the line `(?P<line>[^`]+)` followed by `(?P<question>[^`]+)`$")
)
def _then_stderr_list_and_question(world: World, line: str, question: str) -> None:
    assert world.stderr.startswith(line + "\n" + question), world.stderr
    assert world.stderr.count("for good?") == 1, world.stderr


@then(
    parsers.re(
        r"standard error ends with `(?P<question>[^`]+)`, a line end, and the line "
        r"`(?P<line>[^`]+)`$"
    )
)
def _then_stderr_question_line_end_line(world: World, question: str, line: str) -> None:
    assert world.stderr.endswith(question + "\n" + line + "\n"), world.stderr


@then(
    parsers.re(
        r"standard error starts with the line `(?P<first>[^`]+)` and ends with the line "
        r"`(?P<last>[^`]+)`$"
    )
)
def _then_stderr_starts_and_ends_with_line(world: World, first: str, last: str) -> None:
    lines = world.stderr.splitlines()
    assert lines[:1] == [first], world.stderr
    assert lines[-1:] == [last], world.stderr


@then(
    parsers.re(
        r"standard error ends with one line starting `tq: ` that names the file, says the "
        r"task database is busy, and asks the user to try again$"
    )
)
def _then_stderr_ends_with_busy_line(world: World) -> None:
    last = world.stderr.splitlines()[-1]
    assert last.startswith("tq: "), world.stderr
    assert str(world.db_path) in last, last
    for phrase in (r"\bbusy\b", r"try again"):
        assert re.search(phrase, last, re.IGNORECASE), f"{phrase!r} not in {last!r}"


@then(
    parsers.re(
        r"after the lock is released, `tq list --bin` still shows task (?P<number>\d+) "
        r'"(?P<title>[^"]+)"$'
    )
)
def _then_bin_still_shows(
    world: World, surroundings: Surroundings, number: str, title: str
) -> None:
    lock = surroundings.lock
    assert lock is not None
    lock.execute("ROLLBACK")
    lock.close()
    surroundings.lock = None
    assert world.run(["list", "--bin"]) == 0, world.stderr
    assert f"#{number}  " in world.stdout, world.stdout
    assert title in world.stdout, world.stdout


@then(parsers.re(r"the command prints nothing on standard output$"))
def _then_stdout_empty(world: World) -> None:
    assert world.exit_code is not None
    assert world.stderr != "", "the command should have said why it did nothing"
    assert world.stdout == ""
