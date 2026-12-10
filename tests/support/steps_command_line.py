"""Gherkin steps for the command line itself: titles, usage errors, help, version, long IDs."""

import re
import shlex

from pytest_bdd import parsers, then, when

from support.command_run import CommandRun
from support.configuration import configured_settings
from support.world import TerminalInput, World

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


@when(
    parsers.re(
        r"the user runs `tq done` with one ID made of `(?P<first>[^`]+)`, the escape character "
        r"and `(?P<second>[^`]+)`$"
    )
)
def _when_id_with_escape_character(world: World, first: str, second: str) -> None:
    world.run(["done", first + "\x1b" + second])


@when(
    parsers.re(
        r"the user runs `tq` with one word made of `(?P<first>[^`]+)`, the escape character "
        r"and `(?P<second>[^`]+)`$"
    )
)
def _when_word_with_escape_character(world: World, first: str, second: str) -> None:
    world.run([first + "\x1b" + second])


@when(
    parsers.re(
        r"the user runs `tq list` with one more word made of `(?P<first>[^`]+)`, the escape "
        r"character and `(?P<second>[^`]+)`$"
    )
)
def _when_list_with_escape_word(world: World, first: str, second: str) -> None:
    world.run(["list", first + "\x1b" + second])


@then(
    parsers.re(
        r"(?:the last line of standard error is|standard error ends with the line) "
        r"`(?P<line>[^`]+)`$"
    )
)
def _then_last_stderr_line(world: World, line: str) -> None:
    assert world.stderr.splitlines()[-1] == line, world.stderr


@then(
    parsers.re(
        r"the command prints an error that starts with `(?P<start>[^`]+)` and exits with "
        r"status 1$"
    )
)
@then(
    parsers.re(
        r"the command prints an error that starts `(?P<start>[^`]+)` and exits with status 1$"
    )
)
def _then_error_starts_with(world: World, start: str) -> None:
    assert world.stderr.startswith(start), world.stderr
    assert world.exit_code == 1


@when(parsers.re(r"the user runs `(?P<command>tq add [^`]+)` with no `--due` option$"))
def _when_run_without_due_option(world: World, command: str) -> None:
    assert "--due" not in command
    world.run_command_line(command)


@when(
    parsers.re(
        r"the user runs `tq add` with no title words and enters `(?P<line>[^`]+)` at the "
        r'"Title:" prompt$'
    )
)
def _when_title_entered(world: World, line: str) -> None:
    world.run(["add"], stdin_text=line + "\n")


@when(
    parsers.re(
        r"the user runs `tq add` with no title words at a terminal and enters `(?P<line>[^`]+)` "
        r'at the "Title:" prompt$'
    )
)
def _when_title_entered_at_terminal(world: World, line: str) -> None:
    # The terminal's echo of the Enter key is the terminal's, not the program's standard error:
    # so this input is a terminal that answers a line without printing anything itself.
    world.run(["add"], stdin=TerminalInput(line, echo=False))


@when(
    parsers.re(
        r"the user runs `tq add` with no title words and the line `(?P<line>[^`]+)` piped into it$"
    )
)
def _when_title_piped(world: World, line: str) -> None:
    world.run(["add"], stdin_text=line + "\n")


@when(parsers.re(r"the user runs `tq add` with no title words and an empty line piped into it$"))
def _when_empty_line_piped(world: World) -> None:
    world.run(["add"], stdin_text="\n")


@when(
    parsers.re(
        r"the user runs `tq add` and submits an empty or whitespace-only line at the prompt$"
    )
)
def _when_empty_or_blank_line_submitted(world: World) -> None:
    world.run(["add"], stdin_text="   \n")


@when(
    parsers.re(
        r"the user runs `(?P<command>tq add[^`]*)` with no title words and enters an empty line "
        r"at the prompt$"
    )
)
def _when_empty_line_entered(world: World, command: str) -> None:
    world.run(shlex.split(command)[1:], stdin_text="\n")


@when(
    parsers.re(
        r"the user runs `tq add` with no title words, types `(?P<text>[^`]+)` at the "
        r'"Title:" prompt and ends the input without a line end$'
    )
)
def _when_title_ended_without_line_end(world: World, text: str) -> None:
    world.run(["add"], stdin_text=text)  # a stream with no "\n" after the text


@when(
    parsers.re(
        r'the user runs `tq add` with no title words and ends the input at the "Title:" prompt '
        r"without typing$"
    )
)
def _when_title_prompt_ended(world: World) -> None:
    world.run(["add"], stdin_text="")


@when(
    parsers.re(
        r'the user runs `tq add` with no title words and presses Ctrl-C at the "Title:" prompt$'
    )
)
def _when_title_prompt_interrupted(world: World) -> None:
    world.run(["add"], stdin=TerminalInput(interrupt=True))


@when(parsers.re(r"the user runs `(?P<command>tq add[^`]*)` with no title words$"))
def _when_run_with_no_title_words(world: World, command: str) -> None:
    words = shlex.split(command)
    world.run(words[1:])  # the input is empty: a run that asks for the title ends at once


@when(parsers.re(r"the user runs `tq` with no arguments$"))
def _when_run_with_no_arguments(world: World) -> None:
    world.run([])


@when(
    parsers.re(
        r"the user runs `tq(?: (?P<command>done|undo|rm|restore|purge|dup)(?P<yes> --yes)?)?` "
        r"with the ID made of `(?P<block>\d+)` written (?P<times>\d+) times "
        r"\((?P<digits>\d+) digits\)(?:, followed by `(?P<after>[^`]+)`)?$"
    )
)
def _when_run_with_long_id(
    world: World,
    command: str | None,
    yes: str | None,
    block: str,
    times: str,
    digits: str,
    after: str | None,
) -> None:
    world.long_id = block * int(times)
    assert len(world.long_id) == int(digits)
    argv = [command] if command else []
    if yes:
        argv.append("--yes")
    argv.append(world.long_id)
    if after:
        argv += shlex.split(after)
    world.run(argv)


# --- Then: usage errors and prompts ------------------------------------------


@then(parsers.re(r"the command prints `(?P<line>[^`]+)` on standard error$"))
def _then_prints_on_stderr(world: World, line: str) -> None:
    assert world.stderr == line + "\n", world.stderr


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


@then(parsers.re(r"standard output is the line `(?P<line>[^`]+)`$"))
def _then_stdout_is_line(world: World, line: str) -> None:
    assert world.stdout == line + "\n", world.stdout


@then(parsers.re(r"standard error is `(?P<text>[^`]+)` with no line end$"))
def _then_stderr_is_text(world: World, text: str) -> None:
    assert world.stderr == text, world.stderr


@then(parsers.re(r"standard error is `(?P<text>[^`]+)` followed by one line end$"))
def _then_stderr_is_text_and_line_end(world: World, text: str) -> None:
    assert world.stderr == text + "\n", world.stderr


@then(
    parsers.re(r"standard error is `(?P<text>[^`]+)`, a line end, and the line `(?P<line>[^`]+)`$")
)
def _then_stderr_text_line_end_line(world: World, text: str, line: str) -> None:
    assert world.stderr == text + "\n" + line + "\n", world.stderr


@then(
    parsers.re(
        r"the command prints the prompt, then an error saying a title is required and exits "
        r"with status 1$"
    )
)
def _then_prompt_then_title_required(world: World) -> None:
    assert world.stderr == "Title: \ntq: A title is required.\n", world.stderr
    assert world.exit_code == 1, world.stderr


@then(parsers.re(r"the command prints the error `(?P<line>[^`]+)` and exits with status 1$"))
def _then_prints_the_error(world: World, line: str) -> None:
    assert world.stderr == line + "\n", world.stderr
    assert world.exit_code == 1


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
        r"commands (?P<names>.+), and the line for the task ID form, which starts with "
        r"`(?P<id_start>[^`]+)`$"
    )
)
def _then_stderr_is_the_help(world: World, names: str, id_start: str) -> None:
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
    assert any(line.startswith(id_start) for line in shown.splitlines()), shown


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


# --- Several runs of one scenario: version words, help, unknown words ---------------


@when(
    parsers.re(
        r"the user runs each of "
        r"(?P<commands>`tq (?!add )[^`]+`(?:, `tq [^`]+`)* and `tq [^`]+`)$"
    ),
    target_fixture="each_command",
)
def _when_user_runs_each_command(world: World, commands: str) -> list[CommandRun]:
    """Run every quoted command in turn; keep its words, exit code and both streams."""
    runs: list[CommandRun] = []
    for command in re.findall(r"`tq ([^`]+)`", commands):
        words = shlex.split(command)
        code = world.run(words)
        runs.append(CommandRun(words, code, world.stdout, world.stderr))
    return runs


@then(
    parsers.re(
        r"standard error is the line `(?P<line>[^`]*<word>[^`]*)`, with `<word>` being "
        r"(?P<words>.+) respectively$"
    )
)
def _then_each_stderr_is_line_with_word(
    each_command: list[CommandRun], line: str, words: str
) -> None:
    """Each run's standard error is the line with its word; its standard output is empty."""
    expected_words = re.findall(r"`([^`]+)`", words)
    assert len(expected_words) == len(each_command)
    for run, word in zip(each_command, expected_words, strict=True):
        assert run.stderr == line.replace("<word>", word) + "\n", run
        assert run.stdout == "", run


@then(parsers.re(r"each exits with status (?P<code>\d+)$"))
def _then_each_exits_with_status(each_command: list[CommandRun], code: str) -> None:
    assert [run.code for run in each_command] == [int(code)] * len(each_command), each_command


@then(
    parsers.re(
        r"standard output starts with `(?P<start>[^`]+)` and holds the lines for the "
        r"commands (?P<names>.+), and the line for the task ID form, which starts with "
        r"`(?P<id_start>[^`]+)`$"
    )
)
def _then_each_stdout_is_program_help(
    each_command: list[CommandRun], start: str, names: str, id_start: str
) -> None:
    """Each run printed the program help on standard output and nothing on standard error."""
    for run in each_command:
        assert run.stdout.startswith(start), run
        assert run.stderr == "", run
        lines = [line.strip() for line in run.stdout.splitlines()]
        for command in names.replace("`", "").replace(" and ", ", ").split(", "):
            assert any(line.startswith(command + " ") for line in lines), f"{command}: {lines}"
        assert any(line.startswith(id_start) for line in run.stdout.splitlines()), run


@then(parsers.re(r"standard output starts with `(?P<start>[^`]+)`$"))
def _then_stdout_starts_with(world: World, start: str) -> None:
    assert world.stdout.startswith(start), world.stdout


@then(parsers.re(r"the command does not print the task list$"))
def _then_no_task_list(world: World) -> None:
    assert "buy milk" not in world.stdout, world.stdout


# --- The help words of add after its separator ---------------------------------------


@when(
    parsers.re(
        r"the user runs `(?P<first>tq add -- [^`]+)`, and then `(?P<second>tq add -- [^`]+)`$"
    ),
    target_fixture="each_command",
)
def _when_user_runs_two_adds(world: World, first: str, second: str) -> list[CommandRun]:
    """Run the two quoted commands in turn; keep each one's words, exit code and both streams."""
    runs: list[CommandRun] = []
    for command in (first, second):
        words = shlex.split(command)[1:]
        code = world.run(words)
        runs.append(CommandRun(words, code, world.stdout, world.stderr))
    return runs


@then(
    parsers.re(
        r"standard output is the line `(?P<first>[^`]+)` for the first and the line "
        r"`(?P<second>[^`]+)` for the second$"
    )
)
def _then_each_stdout_line(each_command: list[CommandRun], first: str, second: str) -> None:
    assert [run.stdout for run in each_command] == [first + "\n", second + "\n"], each_command


@then(parsers.re(r"each command exits with status (?P<code>\d+)$"))
def _then_each_command_exits(each_command: list[CommandRun], code: str) -> None:
    assert [run.code for run in each_command] == [int(code)] * len(each_command), each_command


@then(parsers.re(r"`tq list` shows the tasks `(?P<first>[^`]+)` and `(?P<second>[^`]+)`$"))
def _then_list_shows_two_tasks(world: World, first: str, second: str) -> None:
    assert [row["title"] for row in world.tasks()] == [first, second]
    assert world.run(["list"]) == 0, world.stderr
    lines = world.stdout.splitlines()
    assert any(line.endswith(first) for line in lines), world.stdout
    assert any(line.endswith(second) for line in lines), world.stdout
