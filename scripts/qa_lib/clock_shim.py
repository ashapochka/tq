"""The fake clock of the QA runner (ADR-28), copied into the install of ``tq``.

This file runs inside another Python, as ``qa_clock_shim``: it imports the standard
library only, never ``qa_lib``.
"""

from __future__ import annotations

import datetime
import time
from collections.abc import Mapping
from datetime import timedelta, tzinfo

OFFSET_VARIABLE = "QA_CLOCK_OFFSET_SECONDS"
AT_VARIABLE = "QA_CLOCK_AT_SECONDS"


def shifted_datetime(base: type[datetime.datetime], offset_seconds: int) -> type[datetime.datetime]:
    """A subclass of ``base`` whose ``now`` is ``base.now`` plus ``offset_seconds``.

    It changes no global state; every other method is the base's.
    """

    def now(cls: type[datetime.datetime], tz: tzinfo | None = None) -> datetime.datetime:
        return base.now(tz) + timedelta(seconds=offset_seconds)

    return type("ShiftedDatetime", (base,), {"now": classmethod(now)})


def pinned_datetime(base: type[datetime.datetime], at_seconds: int) -> type[datetime.datetime]:
    """A subclass of ``base`` whose ``now`` is exactly ``at_seconds`` at its first call.

    Later calls add the real time since the first, so the clock runs on at the real rate.
    The first call fixes the start, not the import: start-up time never shows in the reading.
    """
    first: float | None = None

    def now(cls: type[datetime.datetime], tz: tzinfo | None = None) -> datetime.datetime:
        nonlocal first
        moment = time.monotonic()
        if first is None:
            first = moment
        return base.fromtimestamp(at_seconds + (moment - first), tz)

    return type("PinnedDatetime", (base,), {"now": classmethod(now)})


def _whole_number(variable: str, value: str, least: str) -> int:
    """``value`` as a whole number, or a ValueError naming ``variable`` and ``least``."""
    if not (value.isascii() and value.isdigit()):
        raise ValueError(f"{variable} must be a whole number {least}, not {value!r}")
    return int(value)


def apply(environ: Mapping[str, str]) -> None:
    """Pin ``datetime.datetime.now`` to ``QA_CLOCK_AT_SECONDS``, or move it ahead.

    ``QA_CLOCK_AT_SECONDS`` (Unix seconds) pins the instant; ``QA_CLOCK_OFFSET_SECONDS`` moves
    the clock ahead by that many seconds. Absent, empty (or ``0`` for the offset), each does
    nothing.

    Raises:
        ValueError: If a value is not a whole number (above 0 for the offset), or both are set.
    """
    offset = _whole_number(OFFSET_VARIABLE, environ.get(OFFSET_VARIABLE) or "0", "above 0")
    at = environ.get(AT_VARIABLE, "")
    at_seconds = _whole_number(AT_VARIABLE, at, "of at least 0") if at else None
    if at_seconds is not None and offset > 0:
        raise ValueError(f"{AT_VARIABLE} and {OFFSET_VARIABLE} cannot both be set")
    current = datetime.datetime
    if at_seconds is not None:
        replacement = pinned_datetime(current, at_seconds)
    elif offset > 0:
        replacement = shifted_datetime(current, offset)
    else:
        replacement = current
    # Replacing the class is this module's whole job, so mypy's refusal is waived.
    # One unconditional statement: the in-process tests then cover it (the copy in
    # site-packages is another file, so the coverage of its subprocess runs does not count).
    datetime.datetime = replacement  # type: ignore[misc]
