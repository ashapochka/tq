"""The fake clock of the QA runner (ADR-28), copied into the install of ``tq``.

This file runs inside another Python, as ``qa_clock_shim``: it imports the standard
library only, never ``qa_lib``.
"""

from __future__ import annotations

import datetime
from collections.abc import Mapping
from datetime import timedelta, tzinfo

OFFSET_VARIABLE = "QA_CLOCK_OFFSET_SECONDS"


def shifted_datetime(base: type[datetime.datetime], offset_seconds: int) -> type[datetime.datetime]:
    """A subclass of ``base`` whose ``now`` is ``base.now`` plus ``offset_seconds``.

    It changes no global state; every other method is the base's.
    """

    def now(cls: type[datetime.datetime], tz: tzinfo | None = None) -> datetime.datetime:
        return base.now(tz) + timedelta(seconds=offset_seconds)

    return type("ShiftedDatetime", (base,), {"now": classmethod(now)})


def apply(environ: Mapping[str, str]) -> None:
    """Move ``datetime.datetime.now`` ahead by the seconds in ``QA_CLOCK_OFFSET_SECONDS``.

    Absent, empty or ``0``, it does nothing.

    Raises:
        ValueError: If the value is not a whole number above zero.
    """
    value = environ.get(OFFSET_VARIABLE) or "0"
    if not (value.isascii() and value.isdigit()):
        raise ValueError(f"{OFFSET_VARIABLE} must be a whole number above 0, not {value!r}")
    offset, current = int(value), datetime.datetime
    # Replacing the class is this module's whole job, so mypy's refusal is waived.
    # One unconditional statement: the in-process tests then cover it (the copy in
    # site-packages is another file, so the coverage of its subprocess runs does not count).
    datetime.datetime = shifted_datetime(current, offset) if offset > 0 else current  # type: ignore[misc]
