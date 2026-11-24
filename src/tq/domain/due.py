"""Domain layer: parsing of due-time text into a moment in time.

Three forms are accepted (spelled out in ``ACCEPTED_FORMS_HELP``):

* ``YYYY-MM-DD HH:MM``: an exact local date and time.
* ``+30m``, ``+2h``, ``+1d``: an offset from now in minutes, hours or days.
* ``HH:MM``: the next time the clock shows that time.

This module is pure: it reads no clock and does no I/O. The current time is
always passed in.
"""

import re
from datetime import datetime, time, timedelta, timezone

from tq.domain.errors import DueTimeError

ACCEPTED_FORMS_HELP = "YYYY-MM-DD HH:MM (for example 2026-11-25 09:00), +30m, +2h, +1d, or HH:MM"
"""The accepted forms in words, used in error messages."""

_OFFSET = re.compile(r"\+(\d+)([mhd])")
_TIME_OF_DAY = re.compile(r"(\d{2}):(\d{2})")
_DATE_TIME = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}")
_DISPLAY_FORMAT = "%Y-%m-%d %H:%M"


def parse_due(text: str, now: datetime) -> datetime:
    """Turn the text of a ``--due`` option into the moment it means.

    Offsets in minutes and hours count elapsed time. An offset in days keeps
    the local wall-clock time, so ``+1d`` is "same time tomorrow" even across a
    daylight-saving change. A bare ``HH:MM`` means its next occurrence: today
    if still ahead, otherwise tomorrow. "Local" means the system time zone.

    Args:
        text: What the user typed after ``--due``. Surrounding whitespace is
            ignored.
        now: The current time. Must be timezone-aware.

    Returns:
        The due moment as a timezone-aware datetime in UTC, strictly after
        ``now``.

    Raises:
        ValueError: If ``now`` is not timezone-aware (a programming error).
        DueTimeError: If the text is not an accepted form, is not a real date
            or time, is too far away to represent, or is not after ``now``.
    """
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    cleaned = text.strip()
    try:
        due = _resolve(cleaned, now.astimezone())
    except (OverflowError, ValueError) as error:
        raise DueTimeError(f"{cleaned!r} is not a real date and time.") from error
    if due <= now:
        shown = due.strftime(_DISPLAY_FORMAT)
        raise DueTimeError(f"The due time {shown} is in the past or now. It must be in the future.")
    return due.astimezone(timezone.utc)


def _resolve(text: str, local_now: datetime) -> datetime:
    """Pick the right form for the text and compute the local due moment."""
    if match := _OFFSET.fullmatch(text):
        return _from_offset(int(match.group(1)), match.group(2), local_now)
    if match := _TIME_OF_DAY.fullmatch(text):
        return _next_time_of_day(int(match.group(1)), int(match.group(2)), local_now)
    if _DATE_TIME.fullmatch(text):
        return datetime.strptime(text, _DISPLAY_FORMAT).astimezone()
    raise DueTimeError(f"Unrecognized due time {text!r}. Use {ACCEPTED_FORMS_HELP}.")


def _from_offset(amount: int, unit: str, local_now: datetime) -> datetime:
    """Add an offset to now: elapsed time for minutes and hours, calendar days for days."""
    if unit == "d":
        wall_clock = local_now.replace(tzinfo=None) + timedelta(days=amount)
        return wall_clock.astimezone()
    if unit == "h":
        return local_now + timedelta(hours=amount)
    return local_now + timedelta(minutes=amount)


def _next_time_of_day(hour: int, minute: int, local_now: datetime) -> datetime:
    """Find the next moment the local clock shows ``hour:minute``, strictly after now."""
    wanted = time(hour, minute)  # raises ValueError for a time such as 25:99
    today = datetime.combine(local_now.date(), wanted).astimezone()
    if today > local_now:
        return today
    tomorrow = datetime.combine(local_now.date() + timedelta(days=1), wanted)
    return tomorrow.astimezone()
