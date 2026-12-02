"""Presentation layer: the task ID form (``tq 3``, ``tq 3 --due fri``) and ``dup``.

The handlers have the same contract as those of ``capture`` and ``changes``:

Args:
    argv: All the words of the command line, the first task ID included.
    stdin: Where prompts are answered (not used here).
    now: The current moment, timezone-aware.
    settings: The configured command name, default due time and limits.

Returns:
    ``EXIT_OK``, after printing the result to standard output.

Raises:
    TqError: A subclass of it, which ``tq.cli.main`` reports with exit code 1.
    SystemExit: From argparse, on --help or a usage error; ``tq.cli.main`` turns it
        into the exit code.
"""

from datetime import datetime
from itertools import takewhile
from typing import TextIO

from tq.cli.exits import EXIT_OK
from tq.cli.parsers import dup_parser, id_parser
from tq.domain.errors import DefaultTimePassedError, TaskDoneError, TaskInBinError, TqError
from tq.domain.settings import Settings
from tq.domain.task_ids import looks_like_task_id
from tq.render.hints import (
    format_command_first_hint,
    format_due_example,
    format_give_a_time,
    format_task_done,
    format_task_in_bin,
)
from tq.render.results import format_confirmation, format_rescheduled
from tq.render.table import format_task_lines
from tq.service.due_text import check_due_or_none
from tq.service.opening import open_task_service

_ID_COMMANDS = ("done", "undo", "rm", "restore", "purge")
"""The commands that take task IDs, which a user may write after the IDs by mistake."""


def id_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run the task ID form: show the named tasks, or give them a new due time (--due).

    See the module docstring for the Args, Returns and Raises of a handler.
    """
    parser = id_parser(settings.command)
    parser.error_hint = _command_first_hint(argv, settings.command)
    args = parser.parse_args(argv)
    if args.due:
        return _reschedule(args.ids, args.due, now, settings)
    return _show(args.ids, now, settings)


def dup_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``dup``: add a copy of one task, with the due time --due gives, if any.

    See the module docstring for the Args, Returns and Raises of a handler.
    """
    args = dup_parser(settings.command).parse_args(argv)
    try:
        # Checked before the database is opened.
        due = check_due_or_none(" ".join(args.due), now, settings) if args.due else None
        service = open_task_service(settings)
        try:
            task = service.duplicate_task(args.id, due, now)
        finally:
            service.close()
    except DefaultTimePassedError as error:
        raise _give_a_time(error, settings, ["dup", str(args.id)], args.due) from error
    print(format_confirmation(task, now))
    return EXIT_OK


def _command_first_hint(argv: list[str], program: str) -> str | None:
    """The hint for a command name right after the leading task IDs, or None.

    The first word that is not a task ID is the candidate. It gets a hint when it is a
    command that takes task IDs, or ``dup`` when the leading IDs plus the IDs right after
    ``dup``, up to the first word that is not one, count exactly one.
    """
    leading = list(takewhile(looks_like_task_id, argv))
    index = len(leading)
    if index == len(argv):
        return None
    word = argv[index]
    others = [*argv[:index], *argv[index + 1 :]]
    if word in _ID_COMMANDS:
        return format_command_first_hint(program, word, others)
    if word == "dup":
        after = list(takewhile(looks_like_task_id, argv[index + 1 :]))
        if len(leading) + len(after) == 1:
            return format_command_first_hint(program, word, others)
    return None


def _show(ids: list[int], now: datetime, settings: Settings) -> int:
    """Print the named tasks, in any state."""
    service = open_task_service(settings)
    try:
        tasks = service.show_tasks(ids)
    finally:
        service.close()
    for line in format_task_lines(tasks, now):
        print(line)
    return EXIT_OK


def _reschedule(ids: list[int], words: list[str], now: datetime, settings: Settings) -> int:
    """Give the named active tasks the due time ``words`` say, and print each one."""
    program = settings.command
    try:
        # Checked before the database is opened.
        due = check_due_or_none(" ".join(words), now, settings)
        service = open_task_service(settings)
        try:
            tasks = service.reschedule_tasks(ids, due)
        finally:
            service.close()
    except TaskInBinError as error:
        raise TqError(format_task_in_bin(program, error.ids)) from error
    except TaskDoneError as error:
        raise TqError(format_task_done(program, error.ids)) from error
    except DefaultTimePassedError as error:
        raise _give_a_time(error, settings, [str(i) for i in ids], words) from error
    for task in tasks:
        print(format_rescheduled(task, now))
    return EXIT_OK


def _give_a_time(
    error: DefaultTimePassedError,
    settings: Settings,
    command_words: list[str],
    due_words: list[str],
) -> TqError:
    """Build the error for a default time that has passed, with an example that names a time."""
    example = format_due_example(settings.command, command_words, due_words)
    return TqError(f"{error} {format_give_a_time(example)}")
