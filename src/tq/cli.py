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
from tq.service import check_due_text, open_task_service

EXIT_OK = 0
EXIT_REFUSED = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130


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
    if argv[0] == "when":
        return _when(argv[1:], now)
    print(
        f"{COMMAND_NAME}: unknown command {argv[0]!r}. Try '{COMMAND_NAME} --help'.",
        file=sys.stderr,
    )
    return EXIT_USAGE


def _add(argv: list[str], stdin: TextIO, now: datetime) -> int:
    """Run ``add``: read the title (asking if needed), store the task, confirm."""
    before, after = _split_at_double_dash(argv)
    args = _add_parser().parse_intermixed_args(before)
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
    print(_confirmation(task, now))
    return EXIT_OK


def _when(argv: list[str], now: datetime) -> int:
    """Run ``when``: say how the words would be read as a due time, storing nothing."""
    args = _when_parser().parse_args(argv)
    print(_format_due(check_due_text(" ".join(args.words), now), now))
    return EXIT_OK


def _split_at_double_dash(argv: list[str]) -> tuple[list[str], list[str]]:
    """Split the arguments at the first ``--``: what is before it, and what is after it.

    Everything after ``--`` is title words, even if it looks like an option.
    """
    if "--" not in argv:
        return argv, []
    index = argv.index("--")
    return argv[:index], argv[index + 1 :]


def _ask_for_title(stdin: TextIO) -> str:
    """Prompt for a title and return the line typed, read as is (no shell involved)."""
    print("Title: ", end="", flush=True)
    return stdin.readline()


def _confirmation(task: Task, now: datetime) -> str:
    """Describe a stored task in one line.

    The line has the ID and title, then the priority if it is not the default,
    then the local due time if there is one.
    """
    line = f"added #{task.id}  {task.title}"
    if task.priority != DEFAULT_PRIORITY:
        line += f"  [{task.priority.label}]"
    if task.due is not None:
        line += f"  (due {_format_due(task.due, now)})"
    return line


def _format_due(due: datetime, now: datetime) -> str:
    """Write a moment in local time as weekday, day, month, [year,] time: ``Fri 27 Nov 17:00``.

    The year is shown only when it is not the current year.
    """
    local = due.astimezone()
    year = f" {local.year}" if local.year != now.astimezone().year else ""
    return f"{local:%a} {local.day} {local:%b}{year} {local:%H:%M}"


def _top_parser() -> argparse.ArgumentParser:
    """Build the parser that only describes the available commands (for help text)."""
    return argparse.ArgumentParser(
        prog=COMMAND_NAME,
        usage=f"{COMMAND_NAME} <command> [options]",
        description="A minimalist task tracker.",
        epilog=(
            "commands:\n"
            f"  add    add a task (see '{COMMAND_NAME} add --help')\n"
            f"  when   show how a due time would be read, without adding a task"
        ),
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
        "--due",
        nargs="+",
        metavar="WORD",
        help=(
            f"when the task is due; all following words up to the next option are read: "
            f"{ACCEPTED_FORMS_HELP}. Put the title first, or end the due words with --"
        ),
    )
    parser.add_argument(
        "-p",
        "--priority",
        metavar="LEVEL",
        help="how important: high, medium or low (or h, m, l, or 1, 2, 3); default medium",
    )
    return parser


def _when_parser() -> argparse.ArgumentParser:
    """Build the parser for ``when``."""
    parser = argparse.ArgumentParser(
        prog=f"{COMMAND_NAME} when",
        description="Show how a due time would be read, without adding a task.",
    )
    parser.add_argument(
        "words", nargs="+", help=f"the due time, as for --due: {ACCEPTED_FORMS_HELP}"
    )
    return parser
