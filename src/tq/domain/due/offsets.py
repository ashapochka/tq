"""Domain layer: due times written as an offset from now.

Two spellings are understood, both case-insensitive after normalization:

* compact: ``+30m``, ``+2h``, ``+1d``, ``+1w`` and combinations such as
  ``+1h30m`` (units: ``m`` minutes, ``h`` hours, ``d`` days, ``w`` weeks);
* spelled out: ``in 2 hours``, ``in 1 day``, ``in 90 minutes`` (singular or
  plural, with ``min(s)`` and ``hr(s)`` as short forms).
"""

import re
from datetime import datetime, timedelta

_COMPACT = re.compile(r"\+((?:\d+[mhdw])+)")
_COMPONENT = re.compile(r"(\d+)([mhdw])")
_SPELLED = re.compile(r"in (\d+) (minutes?|mins?|hours?|hrs?|days?|weeks?)")


def parse_offset(text: str, local_now: datetime) -> datetime | None:
    """Read an offset such as ``+1h30m`` or ``in 2 hours`` as a moment after now.

    Days and weeks keep the local wall-clock time, so ``+1d`` is "same time
    tomorrow" even across a daylight-saving change. Minutes and hours count
    elapsed time. An offset of zero is understood and means now; refusing a due
    time that is not in the future is the caller's job.

    Args:
        text: Normalized due text (lowercase, single spaces).
        local_now: The current time in the local time zone.

    Returns:
        The moment, or ``None`` if the text is not an offset.

    Raises:
        OverflowError: If the offset is too large to represent.
    """
    if match := _COMPACT.fullmatch(text):
        parts = [(int(amount), unit) for amount, unit in _COMPONENT.findall(match.group(1))]
    elif match := _SPELLED.fullmatch(text):
        # The first letter of every spelling identifies its unit: m, h, d or w.
        parts = [(int(match.group(1)), match.group(2)[0])]
    else:
        return None
    return _add(parts, local_now)


def _add(parts: list[tuple[int, str]], local_now: datetime) -> datetime:
    """Add the amounts: calendar days by the wall clock, hours and minutes as elapsed time."""
    days = sum(n for n, unit in parts if unit == "d") + 7 * sum(
        n for n, unit in parts if unit == "w"
    )
    elapsed = timedelta(
        hours=sum(n for n, unit in parts if unit == "h"),
        minutes=sum(n for n, unit in parts if unit == "m"),
    )
    moment = local_now
    if days:
        moment = (local_now.replace(tzinfo=None) + timedelta(days=days)).astimezone()
    return moment + elapsed
