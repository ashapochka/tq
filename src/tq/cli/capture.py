"""Presentation layer: the commands that capture a task, ``add`` and ``when``.

Every command handler in this module has the same contract:

Args:
    argv: The words after the command name.
    stdin: Where prompts are answered.
    now: The current moment, timezone-aware.
    settings: The configured command name, default due time and limits.

Returns:
    ``EXIT_OK``, after printing the result to standard output.

Raises:
    TqError: A subclass of it, which ``tq.cli.main`` reports with exit code 1.
    SystemExit: From argparse, on --help or a usage error; ``tq.cli.main`` turns it
        into the exit code.
"""

import argparse
from datetime import datetime
from typing import TextIO

from tq.cli.capture_parsers import read_add_arguments, read_when_words, split_at_double_dash
from tq.cli.exits import EXIT_OK
from tq.cli.prompts import ask
from tq.domain.due.plain_words import has_plain_word
from tq.domain.errors import DefaultTimePassedError, PartlyRecognizedDueError, TqError
from tq.domain.priority import parse_priority
from tq.domain.settings import Settings
from tq.render.hints import TITLE_FIRST_HINT, format_add_example, format_give_a_time
from tq.render.results import format_confirmation
from tq.render.table import format_due
from tq.service.due_text import check_due_text
from tq.service.new_task import check_new_task
from tq.service.opening import check_data_location, open_task_service


def add_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``add``: read the title (asking if needed), store the task, confirm.

    See the module docstring for the Args, Returns and Raises of a handler.
    """
    before, after = split_at_double_dash(argv)
    args = read_add_arguments(before, settings.command)
    due_text = " ".join(args.due) if args.due else None
    words = [*args.title, *after]
    try:
        title = _title(words, stdin, settings, args, now)
        # Checked before the database is opened.
        new = check_new_task(title, due_text, now, args.priority, settings)
        service = open_task_service(settings)
        try:
            task = service.store_new_task(new, now)
        finally:
            service.close()
    except PartlyRecognizedDueError as error:
        if not has_plain_word(error.rest.split()):
            raise
        raise TqError(f"{error} {TITLE_FIRST_HINT}") from error
    except DefaultTimePassedError as error:
        example = format_add_example(settings.command, words, args.due or [])
        raise TqError(f"{error} {format_give_a_time(example)}") from error
    print(format_confirmation(task, now))
    return EXIT_OK


def when_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``when``: say how the words would be read as a due time, storing nothing.

    See the module docstring for the Args, Returns and Raises of a handler.
    """
    words = read_when_words(argv, settings.command)
    try:
        due = check_due_text(" ".join(words), now, settings)
    except DefaultTimePassedError as error:
        example = f"{settings.command} when today 17:00"
        raise TqError(f"{error} {format_give_a_time(example)}") from error
    print(format_due(due, now))
    return EXIT_OK


def _title(
    words: list[str],
    stdin: TextIO,
    settings: Settings,
    args: argparse.Namespace,
    now: datetime,
) -> str:
    """Join the title words, or ask for the title once the other arguments are checked.

    The checks come first, so that a user is not asked for a title that is refused anyway.
    """
    if words:
        return " ".join(words)
    if args.due:
        check_due_text(" ".join(args.due), now, settings)
    if args.priority is not None:
        parse_priority(args.priority)
    check_data_location(settings)
    return ask("Title: ", stdin)
