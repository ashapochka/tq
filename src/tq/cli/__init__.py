"""Presentation layer: reads arguments and input, prints, and sets exit codes.

This package is the only code that touches the terminal: command-line arguments,
standard input, standard output and error, and the process exit status. It
turns what the user typed into calls on ``TaskService`` and turns the results
and any ``TqError`` into text. This module dispatches; the commands are in
``capture``, ``listing`` and ``changes``.

Exit codes: 0 success, 1 the request was refused (a ``TqError``), 2 the command
line itself was wrong, 130 interrupted with Ctrl-C, 141 the reader of the output
went away (see ``exits``).
"""

import os
import sys
from collections.abc import Callable, Sequence
from datetime import datetime, timezone
from typing import TextIO

from tq import COMMAND_NAME
from tq.cli import exits
from tq.cli.capture import add_command, when_command
from tq.cli.changes import done_command, restore_command, rm_command
from tq.cli.exits import EXIT_INTERRUPTED, EXIT_OK, EXIT_REFUSED, EXIT_USAGE
from tq.cli.listing import list_command
from tq.cli.parsers import installed_version, top_parser
from tq.cli.time_zone import unknown_time_zone
from tq.domain.errors import TqError
from tq.render import format_unknown_time_zone, format_version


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
    unknown_zone = unknown_time_zone(os.environ)
    if unknown_zone is not None:
        print(format_unknown_time_zone(unknown_zone), file=sys.stderr)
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
    if not argv:
        top_parser().print_help(sys.stderr)
        return EXIT_USAGE
    if argv[0] in ("-h", "--help"):
        top_parser().print_help()
        return EXIT_OK
    if argv[0] == "--version":
        print(format_version(installed_version()))
        return EXIT_OK
    handler = _COMMANDS.get(argv[0])
    if handler is None:
        print(
            f"{COMMAND_NAME}: unknown command {argv[0]!r}. Try '{COMMAND_NAME} --help'.",
            file=sys.stderr,
        )
        return EXIT_USAGE
    return handler(argv[1:], stdin, now)


_COMMANDS: dict[str, Callable[[list[str], TextIO, datetime], int]] = {
    "add": add_command,
    "when": when_command,
    "list": list_command,
    "done": done_command,
    "rm": rm_command,
    "restore": restore_command,
}
