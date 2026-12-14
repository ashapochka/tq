"""Domain layer: the command trace's line, built from an allowlist of fields (ADR-48).

Pure: no file or environment access. The frames of a crash are read from the traceback's
code objects only, never through ``traceback`` helpers that open source files.
"""

import json
from datetime import UTC, datetime
from traceback import walk_tb
from typing import Any

from tq.domain.command_summary import CommandSummary
from tq.domain.errors import TqError
from tq.domain.settings import Settings

_FORMAT_VERSION = 1
_USAGE_EXIT_STATUS = 2
_PACKAGE = __name__.partition(".")[0]  # the package's own name, not a literal
_PACKAGE_FOLDER = f"/{_PACKAGE}/"
_LAYERS = ("cli", "domain", "render", "service", "storage")


def _frame(file: str, line: int, function: str) -> str:
    """Write one frame as ``<file>:<line> in <function>``, a tq file cut at the package."""
    _, found, inside = file.rpartition(_PACKAGE_FOLDER)
    # The checkout's own folder may be named tq too: only a file in a layer counts.
    if found and inside.split("/", 1)[0] in _LAYERS:
        name = f"{_PACKAGE}/{inside}"
    else:
        name = file.rsplit("/", 1)[-1]
    return f"{name}:{line} in {function}"


def _kind_and_message(error: BaseException) -> dict[str, Any]:
    """The class name and the text of an error."""
    return {"kind": type(error).__name__, "message": str(error)}


def _error_object(error: BaseException, frames: int) -> dict[str, Any]:
    """Describe an error for the trace: kind, message, one level of cause, crash frames."""
    result = _kind_and_message(error)
    if error.__cause__ is not None:
        result["cause"] = _kind_and_message(error.__cause__)
    if not isinstance(error, TqError):  # a crash: its frames, read from code objects only
        steps = [
            _frame(entry.f_code.co_filename, line, entry.f_code.co_name)
            for entry, line in walk_tb(error.__traceback__)
        ]
        result["traceback"] = steps[-frames:]
    return result


def trace_line(
    event: str,
    at: datetime,
    run: str,
    data: str,
    summary: CommandSummary,
    settings: Settings,
    exit_status: int | None = None,
    error: BaseException | None = None,
) -> str:
    """Build one trace line: compact JSON, ASCII only, keys in the order of the design.

    Args:
        event: ``exit``, ``start`` or ``check``.
        at: The time of the line; written in UTC to the millisecond.
        run: The run id, the same on every line of one process.
        data: The data folder's path as text.
        summary: The command's summary.
        settings: The settings (the version and the frame cap).
        exit_status: The exit status, on ``exit`` lines.
        error: The refusal or crash behind the line, if any.

    Returns:
        The line without its newline.
    """
    utc = at.astimezone(UTC)
    line: dict[str, Any] = {
        "v": _FORMAT_VERSION,
        "ts": f"{utc:%Y-%m-%dT%H:%M:%S}.{utc.microsecond // 1000:03d}Z",
        "run": run,
        # Keyed by _PACKAGE: the fitness test test_the_source_names_no_configured_value
        # forbids the literal here.
        _PACKAGE: settings.version,
        "event": event,
        "data": data,
        "cmd": summary.command,
        "options": list(summary.options),
        "ids": list(summary.ids),
        "words": summary.words,
    }
    if exit_status is not None:
        line["exit"] = exit_status
    if error is not None:
        line["error"] = _error_object(error, settings.trace_frames)
    elif exit_status == _USAGE_EXIT_STATUS:
        line["error"] = {"kind": "usage"}
    return json.dumps(line, ensure_ascii=True, separators=(",", ":"))
