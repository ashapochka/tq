"""Gherkin steps for the command line itself: titles, usage errors, help, version, long IDs."""

import re

from pytest_bdd import parsers, then, when

from support.configuration import configured_settings
from support.world import World

CONTROL_WORDS = {"a tab": "\t", "a line break": "\n"}


# --- When --------------------------------------------------------------------


@when(
    parsers.re(
        r"the user runs `tq add` with the single title word `(?P<first>[^`]+)`, "
        r"(?P<control>a tab|a line break), `(?P<second>[^`]+)`$"
    )
)
def _when_single_word_with_control_character(
    world: World, first: str, control: str, second: str
) -> None:
    world.run(["add", first + CONTROL_WORDS[control] + second])


@when(
    parsers.re(
        r"the user runs `tq add` with no title words and enters `(?P<first>[^`]+)`, the control "
        r'character Ctrl-A, `(?P<second>[^`]+)` at the "Title:" prompt$'
    )
)
def _when_control_character_at_prompt(world: World, first: str, second: str) -> None:
    world.run(["add"], stdin_text=f"{first}\x01{second}\n")


@when(parsers.re(r"the user runs `(?P<command>tq add [^`]+)` with no `--due` option$"))
def _when_run_without_due_option(world: World, command: str) -> None:
    assert "--due" not in command
    world.run_command_line(command)


@when(parsers.re(r"the user runs `tq` with no arguments$"))
def _when_run_with_no_arguments(world: World) -> None:
    world.run([])


@when(
    parsers.re(
        r"the user runs `tq (?P<command>done|undo|rm|restore|purge)(?P<yes> --yes)?` with the "
        r"ID made of `(?P<block>\d+)` written (?P<times>\d+) times \((?P<digits>\d+) digits\)$"
    )
)
def _when_run_with_long_id(
    world: World, command: str, yes: str | None, block: str, times: str, digits: str
) -> None:
    world.long_id = block * int(times)
    assert len(world.long_id) == int(digits)
    world.run([command, *(yes or "").split(), world.long_id])


# --- Then: usage errors and prompts ------------------------------------------


@then(
    parsers.re(
        r"the command prints a usage error with the line `(?P<line>[^`]+)` and exits with "
        r"status 2$"
    )
)
def _then_usage_error_with_line(world: World, line: str) -> None:
    assert world.exit_code == 2, world.stderr
    assert "usage" in world.stderr.lower(), world.stderr
    assert line in world.stderr.splitlines(), world.stderr


@then(parsers.re(r"the command prints the usage error `(?P<line>[^`]+)` and exits with status 2$"))
def _then_usage_error_line(world: World, line: str) -> None:
    assert world.exit_code == 2, world.stderr
    assert "usage" in world.stderr.lower(), world.stderr
    # argparse prints the message as "tq <command>: error: <message>" after the usage line.
    accepted = re.compile(rf"(tq [\w-]+: error: )?{re.escape(line)}")
    assert any(accepted.fullmatch(one) for one in world.stderr.splitlines()), world.stderr


@then(
    parsers.re(
        r"the command prints a usage error naming `(?P<word>[^`]+)` and exits with status 2$"
    )
)
def _then_usage_error_naming(world: World, word: str) -> None:
    assert world.exit_code == 2, world.stderr
    assert "usage" in world.stderr.lower(), world.stderr
    assert word in world.stderr, world.stderr


@then(parsers.re(r"the command does not print the `Title:` prompt$"))
def _then_no_prompt(world: World) -> None:
    assert "Title:" not in world.stdout
    assert "Title:" not in world.stderr


# --- Then: the stored task and the printed lines -------------------------------


@then(
    parsers.re(
        r'a task titled "(?P<title>[^"]+)" is created with the priority '
        r"(?P<level>high|medium|low)$"
    )
)
def _then_titled_task_with_the_priority(world: World, title: str, level: str) -> None:
    (task,) = world.tasks()
    assert task["title"] == title
    assert task["priority"] == {"high": 1, "medium": 2, "low": 3}[level]


@then(parsers.re(r"each run prints the line `(?P<line>[^`]+)`$"))
def _then_each_run_prints_line(world: World, line: str) -> None:
    for output in world.outputs[-2:]:
        assert line in output.splitlines(), output


# --- Then: long IDs ------------------------------------------------------------


@then(
    parsers.re(
        r"the command prints `tq: There is no task #` followed by those (?P<digits>\d+) digits "
        r"and `\.`, and exits with status 1$"
    )
)
def _then_no_task_with_long_id(world: World, digits: str) -> None:
    assert len(world.long_id) == int(digits)
    assert world.stderr == f"tq: There is no task #{world.long_id}.\n"
    assert world.exit_code == 1


# --- Then: help and version ------------------------------------------------------


@then(
    parsers.re(
        r"standard error holds the text that `tq --help` prints, with the lines for the "
        r"commands (?P<names>.+)$"
    )
)
def _then_stderr_is_the_help(world: World, names: str) -> None:
    shown = world.stderr
    first_stdout, first_codes, first_outputs = world.stdout, world.exit_codes[:], world.outputs[:]
    first_code = world.exit_code
    world.run(["--help"])
    help_text = world.stdout
    # later steps judge the first command, not the --help run
    world.stdout, world.stderr, world.exit_code = first_stdout, shown, first_code
    world.exit_codes[:], world.outputs[:] = first_codes, first_outputs
    assert shown == help_text
    lines = [line.strip() for line in shown.splitlines()]
    for command in names.replace("`", "").replace(" and ", ", ").split(", "):
        assert any(line.startswith(command + " ") for line in lines), f"{command}: {lines}"


@then(
    parsers.re(
        r"the command prints the line `tq <version>`, where `<version>` is the version that "
        r"the configuration file of the installed `tq` names$"
    )
)
def _then_prints_the_version(world: World) -> None:
    assert world.stdout == f"tq {configured_settings().version}\n"


@then(parsers.re(r"the options it lists include `--version`$"))
def _then_help_lists_version(world: World) -> None:
    assert world.exit_code == 0, world.stderr
    assert "--version" in world.stdout
