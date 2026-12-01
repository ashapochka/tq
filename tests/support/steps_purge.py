"""Gherkin steps for ``purge``: a terminal that answers, and what the command asks."""

import shlex

from pytest_bdd import parsers, then, when

from support.world import TerminalInput, World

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


@then(parsers.re(r"the command prints nothing on standard output$"))
def _then_stdout_empty(world: World) -> None:
    assert world.exit_code is not None
    assert world.stderr != "", "the command should have said why it did nothing"
    assert world.stdout == ""
