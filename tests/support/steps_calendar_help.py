"""Gherkin steps of the program-help scenarios about ``tq calendar``.

They read the runs the shared "the user runs each of" step kept in ``each_command``.
"""

import re

from pytest_bdd import parsers, then

from support.command_run import CommandRun


def _run_of(each_command: list[CommandRun], command: str) -> CommandRun:
    """The run of a quoted command such as ``tq calendar foo``."""
    words = command.split()[1:]
    found = [run for run in each_command if run.words == words]
    assert len(found) == 1, (command, each_command)
    return found[0]


@then(
    parsers.re(r"the standard output of `(?P<command>tq [^`]+)` holds the line `(?P<line>[^`]+)`$")
)
def _then_stdout_holds_line(each_command: list[CommandRun], command: str, line: str) -> None:
    run = _run_of(each_command, command)
    assert line in run.stdout.splitlines(), run


@then(
    parsers.re(
        r"the standard output of `(?P<one>tq [^`]+)` and of `(?P<two>tq [^`]+)` starts with "
        r"`(?P<start>[^`]+)` and lists `(?P<first>[^`]+)` and `(?P<second>[^`]+)`$"
    )
)
def _then_stdout_lists(
    each_command: list[CommandRun],
    one: str,
    two: str,
    start: str,
    first: str,
    second: str,
) -> None:
    for command in (one, two):
        run = _run_of(each_command, command)
        assert run.stdout.startswith(start), run
        assert first in run.stdout, run
        assert re.search(rf"^\s*{re.escape(second)}\s", run.stdout, re.MULTILINE), run
        assert run.stderr == "", run


@then(parsers.re(r"standard error of `(?P<command>tq [^`]+)` is `(?P<line>[^`]+)`$"))
def _then_stderr_of_is(each_command: list[CommandRun], command: str, line: str) -> None:
    assert _run_of(each_command, command).stderr == line + "\n"


@then(parsers.re(r"standard output of each is empty$"))
def _then_each_stdout_empty(each_command: list[CommandRun]) -> None:
    assert [run.stdout for run in each_command] == [""] * len(each_command), each_command


@then(
    parsers.re(
        r"the last line of standard error of the (?P<which>first|second) is `(?P<line>[^`]+)`$"
    )
)
def _then_last_line_of(each_command: list[CommandRun], which: str, line: str) -> None:
    run = each_command[0 if which == "first" else 1]
    assert run.stderr.splitlines()[-1] == line, run
