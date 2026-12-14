"""Presentation layer: reads arguments and input, prints, and sets exit codes.

This package is the only code that touches the terminal: command-line arguments,
standard input, standard output and error, and the process exit status. It
turns what the user typed into calls on ``TaskService`` and turns the results
and any ``TqError`` into text. This module dispatches; the commands are in
``capture``, ``listing``, ``changes``, ``schedule``, ``purge`` and ``watch``.

Exit codes: 0 success, 1 the request was refused (a ``TqError``), 2 the command
line itself was wrong, 130 interrupted with Ctrl-C, 141 the reader of the output
went away (see ``exits``).
"""

import io
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from typing import TextIO

from tq.cli import exits
from tq.cli.calendar import calendar_command
from tq.cli.capture import add_command, when_command
from tq.cli.changes import done_command, restore_command, rm_command, undo_command
from tq.cli.command_summary import summarize_command
from tq.cli.exits import (
    EXIT_CLOSED_PIPE,
    EXIT_INTERRUPTED,
    EXIT_OK,
    EXIT_REFUSED,
    EXIT_USAGE,
)
from tq.cli.listing import list_command
from tq.cli.parsers import top_parser
from tq.cli.purge import purge_command
from tq.cli.schedule import dup_command, id_command
from tq.cli.trace_output import print_trace_warning
from tq.cli.watch import watch_command
from tq.domain.errors import TqError
from tq.domain.settings import Settings
from tq.domain.task_ids import looks_like_task_id
from tq.render.hints import (
    format_after_version,
    format_unknown_command,
    format_unknown_time_zone,
    format_unreadable_configuration,
    format_version,
)
from tq.service.settings import load_settings
from tq.service.time_zone import unknown_time_zone
from tq.service.tracing import Tracer


def run() -> None:
    """Run the command line interface: the entry point of the installed command.

    Reads the real arguments, standard input and clock, and loads the settings.
    Exits the process with the status ``main`` returns, with 1 and one line on
    standard error when the configuration file cannot be used, or with 141 if the
    reader of the output left. A closed standard input (``sys.stdin`` is ``None``)
    is passed as an empty stream: not a terminal, and at end of input.
    """
    stdin = sys.stdin if sys.stdin is not None else io.StringIO("")
    now = datetime.now(UTC)
    try:
        settings = load_settings()
    except TqError as error:
        package = __name__.split(".")[0]
        program = sys.argv[0].split("/")[-1] or package
        print(format_unreadable_configuration(program, package, str(error)), file=sys.stderr)
        sys.exit(EXIT_REFUSED)
    status = exits.finish(
        lambda: main(sys.argv[1:], stdin, now, settings), sys.stdout, settings.command
    )
    sys.exit(status)


def main(argv: Sequence[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run one command and return the exit code instead of exiting.

    The arguments, input, clock and settings are parameters so that tests can run
    commands in-process, with a controlled clock and without touching the real
    terminal. Output goes to ``sys.stdout`` and ``sys.stderr``.

    Args:
        argv: The command line without the program name, such as
            ``["add", "write", "report"]``.
        stdin: Where answers to prompts are read from.
        now: The current time. Must be timezone-aware.
        settings: The configured command name, version, default due time and limits.

    Returns:
        The exit code described in the module docstring.
    """
    unknown_zone = unknown_time_zone()
    if unknown_zone is not None:
        print(format_unknown_time_zone(settings.command, unknown_zone), file=sys.stderr)
    tracer = Tracer.for_this_process(summarize_command(argv, _COMMANDS), now, settings)
    refusal: TqError | None = None
    try:
        status = _dispatch(list(argv), stdin, now, settings, tracer)
        sys.stdout.flush()  # a closed pipe shows here, inside the try, not after the trace line
    except TqError as error:
        print(f"{settings.command}: {error}", file=sys.stderr)
        status, refusal = EXIT_REFUSED, error
    except KeyboardInterrupt:
        print(file=sys.stderr)
        status = EXIT_INTERRUPTED
    except SystemExit as request:  # argparse exits on --help and on usage errors
        status = request.code if isinstance(request.code, int) else EXIT_OK
    except BrokenPipeError:
        # Not a crash: ``exits.finish`` ends the process silently with 141 (code review F-03).
        print_trace_warning(settings.command, tracer.finish(EXIT_CLOSED_PIPE))
        raise
    except Exception as crash:
        # The traceback and status 1 stay Python's; the trace only notes it (ADR-48).
        print_trace_warning(settings.command, tracer.finish(EXIT_REFUSED, crash))
        raise
    print_trace_warning(settings.command, tracer.finish(status, refusal))
    return status


def _dispatch(
    argv: list[str], stdin: TextIO, now: datetime, settings: Settings, tracer: Tracer
) -> int:
    """Pick the command named by the first word and run it; ``watch`` also gets the tracer."""
    program = settings.command
    if not argv:
        top_parser(program).print_help(sys.stderr)
        return EXIT_USAGE
    if argv[0] in ("-h", "--help"):
        top_parser(program).print_help()
        return EXIT_OK
    if argv[0] == "--version":
        if len(argv) > 1:
            print(format_after_version(program, argv[1]), file=sys.stderr)
            return EXIT_USAGE
        print(format_version(program, settings.version))
        return EXIT_OK
    if looks_like_task_id(argv[0]):
        return id_command(argv, stdin, now, settings)
    if argv[0] == "watch":
        return watch_command(argv[1:], stdin, now, settings, tracer)
    handler = _COMMANDS.get(argv[0])
    if handler is None:
        print(format_unknown_command(program, argv[0]), file=sys.stderr)
        return EXIT_USAGE
    return handler(argv[1:], stdin, now, settings)


_COMMANDS: dict[str, Callable[[list[str], TextIO, datetime, Settings], int]] = {
    "add": add_command,
    "when": when_command,
    "dup": dup_command,
    "list": list_command,
    "done": done_command,
    "undo": undo_command,
    "rm": rm_command,
    "restore": restore_command,
    "purge": purge_command,
    "watch": watch_command,
    "calendar": calendar_command,
}
