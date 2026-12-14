"""Service layer: write the command trace, and never let it fail the command (ADR-48).

``Tracer`` turns a command's events into lines of the trace file. When a line cannot be written,
or the trace variable holds a value tq does not understand, a method returns the warning text
once; after that nothing more is written. ``tq.domain.trace`` (and through it ``json``) is
imported only when a line is written, so a run with tracing off pays nothing for it.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from tq.domain.command_summary import CommandSummary
from tq.domain.errors import TqError
from tq.domain.settings import Settings
from tq.storage.environment import Environment
from tq.storage.paths import data_folder
from tq.storage.trace_file import (
    TraceNotWrittenError,
    TraceSettingError,
    append_line,
    new_run_id,
    trace_target,
)

if TYPE_CHECKING:  # a type only: storage's boundary for the service is its functions
    from tq.storage.trace_file import TraceTarget


class Tracer:
    """Writes the trace lines of one process; returns a warning the first time it fails."""

    def __init__(
        self,
        target: "TraceTarget | None",
        warning: str | None,
        data: str,
        summary: CommandSummary,
        started: datetime,
        settings: Settings,
    ) -> None:
        """Keep what a line needs; use ``for_this_process`` or ``for_environment`` instead.

        Args:
            target: Where to write, or ``None`` for no trace.
            warning: A warning to return at the first call, or ``None``.
            data: The data folder's path as text.
            summary: The command's summary.
            started: When the command started: the time of its ``exit`` line.
            settings: The settings the line needs.
        """
        self._target = target
        self._warning = warning
        self._data = data
        self._summary = summary
        self._exit_at = started
        self._settings = settings
        self._run = new_run_id() if target is not None else ""

    @classmethod
    def for_this_process(
        cls, summary: CommandSummary, now: datetime, settings: Settings
    ) -> "Tracer":
        """Make the tracer of the running process, reading its real environment.

        Args:
            summary: The command's summary.
            now: When the command started.
            settings: The settings.

        Returns:
            The tracer; it does nothing when tracing is off.
        """
        return cls.for_environment(Environment.of_this_process(), summary, now, settings)

    @classmethod
    def for_environment(
        cls,
        environment: Environment,
        summary: CommandSummary,
        now: datetime,
        settings: Settings,
    ) -> "Tracer":
        """Make a tracer that reads the given environment.

        Args:
            environment: The environment holding the trace variable.
            summary: The command's summary.
            now: When the command started.
            settings: The settings.

        Returns:
            The tracer. A value tq does not understand gives no trace and a warning at the
            tracer's first call.
        """
        try:
            target = trace_target(environment, settings)
        except TraceSettingError as error:
            return cls(None, str(error), "", summary, now, settings)
        data = ""
        if target is not None:
            data = str(data_folder(environment, settings.data_directory))
        return cls(target, None, data, summary, now, settings)

    def start(self, at: datetime) -> str | None:
        """Write the ``start`` line of a command that runs on (``watch``).

        Args:
            at: The time of the line.

        Returns:
            The warning to print, or ``None``.
        """
        return self._write("start", at, None, None)

    def check_failed(self, at: datetime, error: TqError) -> str | None:
        """Write a ``check`` line for a check that failed.

        Args:
            at: The time of the line.
            error: The failure.

        Returns:
            The warning to print, or ``None``.
        """
        return self._write("check", at, None, error)

    def stop_at(self, at: datetime) -> None:
        """Stamp the ``exit`` line with the time the command stopped, not the time it started.

        Args:
            at: When ``watch`` stopped (Ctrl-C or the end of ``--once``).
        """
        self._exit_at = at

    def finish(self, exit_status: int, error: BaseException | None = None) -> str | None:
        """Write the ``exit`` line, stamped with the start time, or the time ``stop_at`` gave.

        Args:
            exit_status: The exit status.
            error: The refusal or crash behind it, if any; none for a usage error.

        Returns:
            The warning to print, or ``None``.
        """
        return self._write("exit", self._exit_at, exit_status, error)

    def _write(
        self, event: str, at: datetime, exit_status: int | None, error: BaseException | None
    ) -> str | None:
        """Write one line; return the warning when it is due, else ``None``."""
        if self._warning is not None:
            warning, self._warning = self._warning, None
            return warning
        if self._target is None:
            return None
        from tq.domain.trace import trace_line

        try:
            line = trace_line(
                event, at, self._run, self._data, self._summary, self._settings, exit_status, error
            )
            append_line(self._target, line)
        except ValueError:  # json cannot encode an ID of more than 4300 digits
            failure = TraceNotWrittenError(self._target.path, "the line could not be encoded")
        except TraceNotWrittenError as not_written:
            failure = not_written
        else:
            return None
        self._target = None  # no more lines in this process
        return str(failure)
