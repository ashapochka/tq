"""Presentation layer: exit codes, and ending the process cleanly, also when the reader went away.

When ``tq``'s output goes to another program that stops reading early, as in
``tq list | head -1``, the next write or the final flush fails with
``BrokenPipeError``. That is not an error the user made or can fix, so ``tq``
stops silently with status 141, which is what shells report for a command
stopped by a closed pipe (128 + SIGPIPE). The work of the command is already
done by then: a ``done`` whose confirmation could not be printed is still done.
Output that cannot be written for another reason (a full disk) is reported in one
line with status 1. A closed standard error is not handled: nothing can be said then.
"""

import os
import sys
from collections.abc import Callable
from typing import TextIO

EXIT_OK = 0
EXIT_REFUSED = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130
EXIT_CLOSED_PIPE = 141
EXIT_FAILED_OUTPUT = 1  # same status as EXIT_REFUSED, kept apart: output not written, not a refusal


def finish(command: Callable[[], int], stdout: TextIO, program: str) -> int:
    """Run the command, flush its output and return the exit status for the process.

    Args:
        command: Runs one command and returns its exit status.
        stdout: The stream the command prints to; flushed before returning.
        program: The command name that starts the line reporting an output failure.

    Returns:
        The command's status; ``EXIT_CLOSED_PIPE`` when the reader of ``stdout``
        went away (``stdout`` is then pointed at the null device, so that the
        interpreter's own last flush stays silent); ``EXIT_FAILED_OUTPUT`` when the
        output could not be written for another reason.
    """
    try:
        code = command()
        stdout.flush()
    except BrokenPipeError:
        _silence(stdout)
        return EXIT_CLOSED_PIPE
    except OSError as error:  # a full disk or device: one line, not a traceback
        print(f"{program}: cannot write the output: {error.strerror or error}", file=sys.stderr)
        return EXIT_FAILED_OUTPUT
    return code


def _silence(stdout: TextIO) -> None:
    """Point the stream's file descriptor at the null device, if it has one."""
    try:
        descriptor = stdout.fileno()
    except (AttributeError, OSError, ValueError):
        return  # an in-memory stream: nothing will be flushed to a pipe later
    null = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(null, descriptor)
    finally:
        os.close(null)
