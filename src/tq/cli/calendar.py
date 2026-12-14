"""Presentation layer: ``calendar``, which connects tq to a Google calendar or disconnects it.

``calendar_command`` has the contract of the handlers in ``tq.cli.changes``. Its service
modules are imported inside the handler, so that every other command starts without them
(ADR-47 rule 9). This is also the one module that flushes the terminal (ADR-49 rule 3e).
"""

import argparse
import sys
from datetime import datetime
from typing import TextIO

from tq.cli.command_parser import CommandParser
from tq.cli.exits import EXIT_OK, EXIT_USAGE
from tq.domain.calendar_errors import CalendarError
from tq.domain.quoting import quoted
from tq.domain.settings import Settings
from tq.render.calendar_text import (
    calendar_hint,
    connect_intro,
    connect_prompt,
    connect_prompt_again,
    connect_success,
    disconnect_message,
)


def calendar_parser(program: str) -> CommandParser:
    """Build the parser of ``calendar`` itself, which only lists its two subcommands in its help."""
    return CommandParser(
        prog=f"{program} calendar",
        usage=f"{program} calendar <connect|disconnect> [options]",
        allow_abbrev=False,
        description="Connect a Google calendar for your tasks, or disconnect it.",
        epilog=(
            "  connect [--client-file PATH]  sign in to Google and "
            f'create the calendar "{program}"\n'
            f"  disconnect                    end the sign-in; {program} keeps the client"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )


def _connect_parser(program: str) -> CommandParser:
    """Build the parser for ``calendar connect``: the optional ``--client-file``."""
    parser = CommandParser(
        prog=f"{program} calendar connect",
        allow_abbrev=False,
        description=f'Sign in to Google and create the calendar "{program}".',
    )
    parser.add_argument(
        "--client-file",
        metavar="PATH",
        help="the client file downloaded from the Google Cloud console; needed the first time",
    )
    return parser


def _disconnect_parser(program: str) -> CommandParser:
    """Build the parser for ``calendar disconnect``: no arguments."""
    return CommandParser(
        prog=f"{program} calendar disconnect",
        allow_abbrev=False,
        description=f"End the sign-in to Google; {program} keeps the client.",
    )


def read_pasted_line(stdin: TextIO, max_read_bytes: int) -> str | None:
    """Read one line, at most ``max_read_bytes``; a longer line's rest is read and dropped."""
    line = stdin.readline(max_read_bytes)
    rest = line
    while len(rest) >= max_read_bytes and not rest.endswith("\n"):
        rest = stdin.readline(max_read_bytes)
    return line or None


def terminal_descriptor(stdin: TextIO) -> int | None:
    """The file descriptor of ``stdin``, or ``None`` when the stream has none (in-memory input)."""
    try:
        return stdin.fileno()
    except (AttributeError, OSError, ValueError):
        return None


def flush_terminal(stdin: TextIO) -> None:
    """Discard the input the terminal holds unread, so a late paste never reaches the shell."""
    if stdin.isatty():
        import termios  # inside, so no other command loads it at start-up (ADR-49 rule 3e)

        termios.tcflush(stdin.fileno(), termios.TCIFLUSH)


class _WaitPrompt:
    """The prompt while connect waits; its line ends once, unless a typed line's echo did."""

    def __init__(self, stdin: TextIO, settings: Settings) -> None:
        self._stdin = stdin
        self._settings = settings
        self._open = False

    def show_link(self, link: str) -> None:
        """Print the intro and the link on standard output, then the first prompt."""
        for line in connect_intro(link, self._settings.command):
            print(line)
        sys.stdout.flush()
        self._write(connect_prompt(self._settings.calendar_sign_in_seconds))

    def read(self) -> str | None:
        """Read a pasted line; a terminal's echo ends a line typed with its end."""
        line = read_pasted_line(self._stdin, self._settings.calendar_max_read_bytes)
        if line is not None and self._stdin.isatty() and line.endswith("\n"):
            self._open = False
        return line

    def ask_again(self) -> None:
        """Close the earlier prompt's line and ask for the address again."""
        self.close()
        self._write(connect_prompt_again(self._settings.command))

    def close(self) -> None:
        """End the prompt's line, once, unless a typed line already did."""
        if self._open:
            print(file=sys.stderr)
            self._open = False

    def _write(self, prompt: str) -> None:
        print(prompt, end="", file=sys.stderr, flush=True)
        self._open = True


def _with_hint(error: CalendarError, program: str) -> CalendarError:
    """Add the hint sentence to a refusal that has a hint; give the same error back."""
    if error.hint is not None:
        error.add_hint(calendar_hint(error.hint, program))
    return error


def calendar_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``calendar``: ``connect`` or ``disconnect``.

    See ``tq.cli.changes`` for the Args, Returns and Raises of a handler. A refusal comes
    as the ``CalendarError`` itself, with its hint sentence added, so its text is the
    whole line.
    """
    program = settings.command
    word = argv[0] if argv else None
    if word is None:
        reason = "calendar needs connect or disconnect"
    elif word in ("-h", "--help"):
        calendar_parser(program).print_help()
        return EXIT_OK
    elif word == "connect":
        return _connect(argv[1:], stdin, settings)
    elif word == "disconnect":
        _disconnect_parser(program).parse_args(argv[1:])
        return _disconnect(settings)
    else:
        reason = f"unknown calendar command {quoted(word)}"
    print(f"{program}: {reason}. Try '{program} calendar --help'.", file=sys.stderr)
    return EXIT_USAGE


def _connect(argv: list[str], stdin: TextIO, settings: Settings) -> int:
    """Run ``calendar connect``: sign in, then say what happened."""
    from tq.service.calendar_connect import calendar_connection

    program = settings.command
    args = _connect_parser(program).parse_args(argv)
    prompt = _WaitPrompt(stdin, settings)
    try:
        outcome = calendar_connection(settings).connect(
            args.client_file,
            prompt.show_link,
            terminal_descriptor(stdin),
            prompt.read,
            prompt.ask_again,
        )
    except CalendarError as error:
        prompt.close()
        flush_terminal(stdin)
        raise _with_hint(error, program) from None
    prompt.close()
    flush_terminal(stdin)
    for line in connect_success(outcome, args.client_file is not None, program):
        print(line)
    return EXIT_OK


def _disconnect(settings: Settings) -> int:
    """Run ``calendar disconnect``: end the sign-in, then say what happened."""
    from tq.service.calendar_disconnect import calendar_disconnection, disconnect_calendar

    try:
        outcome = disconnect_calendar(*calendar_disconnection(settings))
    except CalendarError as error:
        raise _with_hint(error, settings.command) from None
    for line in disconnect_message(outcome, settings.command):
        print(line)
    return EXIT_OK
