"""Presentation layer: reads arguments and input, prints, and sets exit codes.

This is the only module that touches the terminal: command-line arguments,
standard input, standard output and error, and the process exit status. It
turns what the user typed into calls on ``TaskService`` and turns the results
and any ``TqError`` into text.

Exit codes: 0 success, 1 the request was refused (a ``TqError``), 2 the command
line itself was wrong, 130 interrupted with Ctrl-C.
"""

import argparse
import sys
from collections.abc import Sequence
from datetime import datetime, timezone
from typing import TextIO

from tq import COMMAND_NAME
from tq.domain.due import ACCEPTED_FORMS_HELP
from tq.domain.errors import TqError
from tq.domain.priority import DEFAULT_PRIORITY
from tq.domain.task import Task
from tq.service import open_task_service

EXIT_OK = 0
EXIT_REFUSED = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130

_DISPLAY_TIME_FORMAT = "%Y-%m-%d %H:%M"


def run() -> None:
    """Run the command line interface: the entry point of the installed command.

    Reads the real arguments, standard input and clock, and exits the process
    with the status ``main`` returns.
    """
    sys.exit(main(sys.argv[1:], sys.stdin, datetime.now(timezone.utc)))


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
    top = _top_parser()
    if not argv:
        top.print_usage(sys.stderr)
        return EXIT_USAGE
    if argv[0] in ("-h", "--help"):
        top.print_help()
        return EXIT_OK
    if argv[0] == "add":
        return _add(argv[1:], stdin, now)
    print(
        f"{COMMAND_NAME}: unknown command {argv[0]!r}. Try '{COMMAND_NAME} --help'.",
        file=sys.stderr,
    )
    return EXIT_USAGE


def _add(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``add``: read the title (asking if needed), store the task, confirm."""
    args = _add_parser().parse_intermixed_args(argv)
    title = " ".join(args.title) if args.title else _ask_for_title(stdin)
    service = open_task_service()
    try:
        task = service.add_task(title, args.due, now, args.priority)
    finally:
        service.close()
    print(_confirmation(task))
    return EXIT_OK


def _ask_for_title(stdin: TextIO) -> str:
    """Prompt for a title and return the line typed, read as is (no shell involved)."""
    print("Title: ", end="", flush=True)
    return stdin.readline()


def _confirmation(task: Task) -> str:
    """Describe a stored task in one line.

    The line has the ID and title, then the priority if it is not the default,
    then the local due time if there is one.
    """
    line = f"added #{task.id}  {task.title}"
    if task.priority != DEFAULT_PRIORITY:
        line += f"  [{task.priority.label}]"
    if task.due is not None:
        line += f"  (due {task.due.astimezone().strftime(_DISPLAY_TIME_FORMAT)})"
    return line


def _top_parser() -> argparse.ArgumentParser:
    """Build the parser that only describes the available commands (for help text)."""
    return argparse.ArgumentParser(
        prog=COMMAND_NAME,
        usage=f"{COMMAND_NAME} <command> [options]",
        description="A minimalist task tracker.",
        epilog=f"commands:\n  add    add a task (see '{COMMAND_NAME} add --help')",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )


def _add_parser() -> argparse.ArgumentParser:
    """Build the parser for the options of ``add``."""
    parser = argparse.ArgumentParser(prog=f"{COMMAND_NAME} add", description="Add a task.")
    parser.add_argument(
        "title",
        nargs="*",
        help="the words of the title; no quotes needed. If left out, you are asked for it",
    )
    parser.add_argument(
        "--due", metavar="WHEN", help=f"when the task is due: {ACCEPTED_FORMS_HELP}"
    )
    parser.add_argument(
        "-p",
        "--priority",
        metavar="LEVEL",
        help="how important: high, medium or low (or h, m, l, or 1, 2, 3); default medium",
    )
    return parser
