"""Presentation layer: reads arguments and input, prints, and sets exit codes.

This package is the only code that touches the terminal: command-line arguments,
standard input, standard output and error, and the process exit status. It
turns what the user typed into calls on ``TaskService`` and turns the results
and any ``TqError`` into text.

Exit codes: 0 success, 1 the request was refused (a ``TqError``), 2 the command
line itself was wrong, 130 interrupted with Ctrl-C, 141 the reader of the output
went away (see ``exits``).
"""

import argparse
import sys
from collections.abc import Callable, Sequence
from datetime import datetime, timezone
from typing import TextIO

from tq import COMMAND_NAME
from tq.cli import exits
from tq.cli.parsers import (
    add_parser,
    done_parser,
    list_parser,
    restore_parser,
    rm_parser,
    split_at_double_dash,
    top_parser,
    when_parser,
)
from tq.domain.errors import TqError
from tq.domain.task import Outcome
from tq.domain.views import View
from tq.render import (
    format_confirmation,
    format_done,
    format_due,
    format_removed,
    format_restored,
    format_task_table,
)
from tq.service import TaskService, check_due_text, open_task_service

EXIT_OK = 0
EXIT_REFUSED = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130


def run() -> None:
    """Run the command line interface: the entry point of the installed command.

    Reads the real arguments, standard input and clock, and exits the process
    with the status ``main`` returns, or 141 if the reader of the output left.
    """
    now = datetime.now(timezone.utc)
    sys.exit(exits.finish(lambda: main(sys.argv[1:], sys.stdin, now), sys.stdout))


def main(argv: Sequence[str], stdin: TextIO, now: datetime) -> int:
    """Run one command and return the exit code instead of exiting.

    The arguments, input and clock are parameters so that tests can run commands
    in-process, with a controlled clock and without touching the real terminal.
    Output goes to ``sys.stdout`` and ``sys.stderr``.

    Args:
        argv: The command line without the program name, such as
            ``["add", "write", "report"]``.
        stdin: Where answers to prompts are read from.
        now: The current time. Must be timezone-aware.

    Returns:
        The exit code described in the module docstring.
    """
    try:
        return _dispatch(list(argv), stdin, now)
    except TqError as error:
        print(f"{COMMAND_NAME}: {error}", file=sys.stderr)
        return EXIT_REFUSED
    except KeyboardInterrupt:
        print(file=sys.stderr)
        return EXIT_INTERRUPTED
    except SystemExit as request:  # argparse exits on --help and on usage errors
        return request.code if isinstance(request.code, int) else EXIT_OK


def _dispatch(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Pick the command named by the first word and run it."""
    top = top_parser()
    if not argv:
        top.print_usage(sys.stderr)
        return EXIT_USAGE
    if argv[0] in ("-h", "--help"):
        top.print_help()
        return EXIT_OK
    handler = _COMMANDS.get(argv[0])
    if handler is None:
        print(
            f"{COMMAND_NAME}: unknown command {argv[0]!r}. Try '{COMMAND_NAME} --help'.",
            file=sys.stderr,
        )
        return EXIT_USAGE
    return handler(argv[1:], stdin, now)


def _add(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``add``: read the title (asking if needed), store the task, confirm."""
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


def _when(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``when``: say how the words would be read as a due time, storing nothing."""
    args = when_parser().parse_args(argv)
    print(format_due(check_due_text(" ".join(args.words), now), now))
    return EXIT_OK


def _list(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``list``: print the active tasks, or the done tasks or the bin on request.

    Nothing is changed.
    """
    args = list_parser().parse_args(argv)
    view = View.DONE if args.done else View.BIN if args.bin else View.ACTIVE
    service = open_task_service()
    try:
        tasks = service.list_tasks(view)
    finally:
        service.close()
    for line in format_task_table(tasks, now, view):
        print(line)
    return EXIT_OK


def _done(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``done``: mark the named tasks done and say what happened to each."""
    return _change_tasks(done_parser(), argv, now, TaskService.complete_tasks, format_done)


def _rm(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``rm``: move the named tasks to the bin and say how to undo it."""
    return _change_tasks(rm_parser(), argv, now, TaskService.remove_tasks, format_removed)


def _restore(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``restore``: take the named tasks out of the bin."""

    def restore(service: TaskService, ids: Sequence[int], moment: datetime) -> list[Outcome]:
        return service.restore_tasks(ids)

    return _change_tasks(restore_parser(), argv, now, restore, format_restored)


def _change_tasks(
    parser: argparse.ArgumentParser,
    argv: list[str],
    now: datetime,
    action: Callable[[TaskService, Sequence[int], datetime], list[Outcome]],
    describe: Callable[[Outcome], str],
) -> int:
    """Read task IDs, apply ``action`` to them as one all-or-nothing step, print each result."""
    ids = parser.parse_args(argv).ids
    service = open_task_service()
    try:
        outcomes = action(service, ids, now)
    finally:
        service.close()
    for outcome in outcomes:
        print(describe(outcome))
    return EXIT_OK


def _ask_for_title(stdin: TextIO) -> str:
    """Prompt for a title and return the line typed, read as is (no shell involved)."""
    print("Title: ", end="", flush=True)
    return stdin.readline()


_COMMANDS: dict[str, Callable[[list[str], TextIO, datetime], int]] = {
    "add": _add,
    "when": _when,
    "list": _list,
    "done": _done,
    "rm": _rm,
    "restore": _restore,
}
