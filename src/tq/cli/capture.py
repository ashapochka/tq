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

from tq.cli.exits import EXIT_OK
from tq.cli.parsers import add_parser, read_when_words, split_at_double_dash
from tq.domain.errors import DefaultTimePassedError, PartlyRecognizedDueError, TqError
from tq.domain.settings import Settings
from tq.render import (
    TITLE_FIRST_HINT,
    format_confirmation,
    format_dash_title_hint,
    format_due,
    format_give_a_time,
)
from tq.service.due_text import check_due_text
from tq.service.new_task import check_new_task
from tq.service.opening import open_task_service


def add_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``add``: read the title (asking if needed), store the task, confirm.

    See the module docstring for the Args, Returns and Raises of a handler.
    """
    before, after = split_at_double_dash(argv)
    args = _parse_add_arguments(before, settings.command)
    due_text = " ".join(args.due) if args.due else None
    words = [*args.title, *after]
    try:
        if not words and due_text is not None:
            check_due_text(due_text, now, settings)  # a mistake in the due time comes before asking
        title = " ".join(words) if words else _ask_for_title(stdin)
        # Checked before the database is opened.
        new = check_new_task(title, due_text, now, args.priority, settings)
        service = open_task_service(settings)
        try:
            task = service.store_new_task(new, now)
        finally:
            service.close()
    except PartlyRecognizedDueError as error:
        raise TqError(f"{error} {TITLE_FIRST_HINT}") from error
    except DefaultTimePassedError as error:
        raise TqError(f"{error} {format_give_a_time('--due today 17:00')}") from error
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


def _parse_add_arguments(argv: list[str], program: str) -> argparse.Namespace:
    """Read the arguments of ``add``; a first unknown word with one dash gets a title hint."""
    parser = add_parser(program)
    lookalike = _short_option_lookalike(argv)
    if lookalike is not None:
        hint = format_dash_title_hint(program, lookalike)
        parser.error(f"unrecognized arguments: {lookalike}\n{hint}")
    args, extras = parser.parse_known_intermixed_args(argv)
    if extras:
        message = f"unrecognized arguments: {' '.join(extras)}"
        if extras[0].startswith("-") and not extras[0].startswith("--"):
            message += f"\n{format_dash_title_hint(program, extras[0])}"
        parser.error(message)
    return args


def _short_option_lookalike(argv: list[str]) -> str | None:
    """The first word that argparse would read as a short option plus text, like ``-pizza``.

    argparse reads ``-pizza`` as ``-p izza`` and ``-hot`` as ``-h``; such a word is more likely
    a title word, so it is refused. Dash-digit words (``-5``, ``-1h``) are values, a bare
    two-character option (``-p``, ``-x``) is left to argparse, and the value right after
    ``-p`` is not a lookalike.
    """
    previous = ""
    for word in argv:
        is_value_of_priority = previous == "-p"
        previous = word
        if is_value_of_priority:
            continue
        one_dash = word.startswith("-") and not word.startswith("--")
        if one_dash and len(word) > 2 and not word[1].isdigit():
            return word
    return None


def _ask_for_title(stdin: TextIO) -> str:
    """Prompt for a title and return the line typed, read as is (no shell involved)."""
    print("Title: ", end="", flush=True)
    return stdin.readline()
