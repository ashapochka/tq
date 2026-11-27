"""Presentation layer: the commands that capture a task, ``add`` and ``when``.

Every command handler in this module has the same contract:

Args:
    argv: The words after the command name.
    stdin: Where prompts are answered.
    now: The current moment, timezone-aware.

Returns:
    ``EXIT_OK``, after printing the result to standard output.

Raises:
    TqError: A subclass of it, which ``tq.cli.main`` reports with exit code 1.
    SystemExit: From argparse, on --help or a usage error; ``tq.cli.main`` turns it
        into the exit code.
"""

from datetime import datetime
from typing import TextIO

from tq.cli.exits import EXIT_OK
from tq.cli.parsers import add_parser, split_at_double_dash, when_parser
from tq.render import format_confirmation, format_due
from tq.service.due_text import check_due_text
from tq.service.opening import open_task_service


def add_command(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``add``: read the title (asking if needed), store the task, confirm.

    See the module docstring for the Args, Returns and Raises of a handler.
    """
    before, after = split_at_double_dash(argv)
    args = add_parser().parse_intermixed_args(before)
    due_text = " ".join(args.due) if args.due else None
    words = [*args.title, *after]
    if not words and due_text is not None:
        check_due_text(due_text, now)  # a mistake in the due time comes before asking for a title
    title = " ".join(words) if words else _ask_for_title(stdin)
    service = open_task_service()
    try:
        task = service.add_task(title, due_text, now, args.priority)
    finally:
        service.close()
    print(format_confirmation(task, now))
    return EXIT_OK


def when_command(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``when``: say how the words would be read as a due time, storing nothing.

    See the module docstring for the Args, Returns and Raises of a handler.
    """
    args = when_parser().parse_args(argv)
    print(format_due(check_due_text(" ".join(args.words), now), now))
    return EXIT_OK


def _ask_for_title(stdin: TextIO) -> str:
    """Prompt for a title and return the line typed, read as is (no shell involved)."""
    print("Title: ", end="", flush=True)
    return stdin.readline()
