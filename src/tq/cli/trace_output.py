"""Command-line layer: the trace calls ``main`` and ``watch`` share (ADR-48).

Printing the trace's warning and the ``watch`` trace events live here, apart from ``exits``,
which imports nothing from the service.
"""

import contextlib
import sys
from datetime import datetime

from tq.domain.errors import TqError
from tq.service.tracing import Tracer


def print_trace_warning(program: str, warning: str | None) -> None:
    """Print the trace's warning on standard error, after the command's own output (ADR-48).

    Args:
        program: The command name that starts the line.
        warning: The text a tracer returned, or ``None`` for nothing to say.
    """
    if warning is not None:
        # The warning comes after the output, also when both reach a pipe; a closed pipe is
        # the command's to report, not the warning's.
        with contextlib.suppress(OSError):
            sys.stdout.flush()
        print(f"{program}: warning: {warning}", file=sys.stderr)


def trace_start(tracer: Tracer | None, program: str, at: datetime) -> None:
    """Write ``watch``'s ``start`` line and print the warning if it fails; no tracer, no-op."""
    if tracer is not None:
        print_trace_warning(program, tracer.start(at))


def trace_stop(tracer: Tracer | None, at: datetime) -> None:
    """Give the ``exit`` line of ``watch`` the time it stopped; no tracer, no-op."""
    if tracer is not None:
        tracer.stop_at(at)


def trace_failed_check(tracer: Tracer | None, program: str, at: datetime, error: TqError) -> None:
    """Write a ``check`` line for a failed check, as ``trace_start`` does."""
    if tracer is not None:
        print_trace_warning(program, tracer.check_failed(at, error))
