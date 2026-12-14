"""Persistence layer: the command trace's file, where it is and how a line is appended (ADR-48)."""

import errno
import os
from dataclasses import dataclass
from pathlib import Path

from tq.domain.errors import TqError
from tq.domain.quoting import quoted
from tq.domain.settings import Settings
from tq.storage.environment import Environment


@dataclass(frozen=True)
class TraceTarget:
    """Where the trace goes.

    Attributes:
        path: The trace file.
        make_folder: Whether tq makes the file's missing folders (the state home's file, not
            a file named by an absolute path).
    """

    path: Path
    make_folder: bool


class TraceNotWrittenError(TqError):
    """The trace file could not be made, opened or written."""

    def __init__(self, path: Path, reason: str) -> None:
        """Build the message from the file and the reason.

        Args:
            path: The trace file.
            reason: The OS reason, starting with a lower case letter.
        """
        super().__init__(
            f"cannot write the trace file {quoted(str(path))}: {reason}; "
            "the command itself is not affected."
        )


class TraceSettingError(TqError):
    """The trace variable holds a value that is neither a switch nor an absolute path."""

    def __init__(self, variable: str, value: str) -> None:
        """Build the message from the variable's name and value.

        Args:
            variable: The name of the trace variable.
            value: The value found there.
        """
        super().__init__(
            f"{variable} is {quoted(value)}, which is not understood; set it to 1 or an absolute "
            "file path to trace, or to 0 for no trace."
        )


def trace_target(environment: Environment, settings: Settings) -> TraceTarget | None:
    """Find where to trace, from the trace variable.

    Args:
        environment: The environment to read.
        settings: The names of the variable, the folder and the file.

    Returns:
        ``None`` when the variable is unset, empty or ``0``; the file in the state home for
        ``1``; the file the variable names for an absolute path.

    Raises:
        TraceSettingError: If the value is none of those.
    """
    value = environment.variable(settings.trace_variable)
    if value in ("", "0"):
        return None
    if value == "1":
        folder = environment.state_home() / settings.data_directory
        return TraceTarget(folder / settings.trace_file, make_folder=True)
    if Path(value).is_absolute():
        return TraceTarget(Path(value), make_folder=False)
    raise TraceSettingError(settings.trace_variable, value)


def append_line(target: TraceTarget, line: str) -> None:
    """Append one line and a newline to the trace file, in one write.

    The file is created owner-only (0o600), and so are the folders tq makes (0o700).

    Args:
        target: Where to write.
        line: The line, without its newline.

    Raises:
        TraceNotWrittenError: If a folder cannot be made or the file cannot be opened or
            written.
    """
    descriptor = -1
    try:
        if target.make_folder:
            target.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        descriptor = os.open(target.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        os.write(descriptor, f"{line}\n".encode())
    except OSError as error:
        reason = error.strerror or str(error)
        # mkdir says "file exists" for a plain file where the folder goes: say what it is.
        if isinstance(error, FileExistsError):
            reason = os.strerror(errno.ENOTDIR)
        raise TraceNotWrittenError(target.path, f"{reason[:1].lower()}{reason[1:]}") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def new_run_id() -> str:
    """Make a random run id: 12 lowercase hex characters (not ``secrets``: start-up time)."""
    return os.urandom(6).hex()
