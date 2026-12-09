"""Read the value of a ``@clock`` line of a QA scenario (ADR-43)."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# One space between date and time, two digits each; ``re.ASCII`` keeps other scripts' digits out.
FORMAT = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}(:\d{2})?", re.ASCII)


def read_clock(value: str, zone: str | None) -> int | None:
    """The Unix seconds of the local time ``value`` in ``zone`` (UTC when None or empty).

    Returns None when the value is not ``YYYY-MM-DD HH:MM[:SS]`` of a real moment, when
    ``zoneinfo`` cannot read the zone, or when the time does not exist or occurs twice in the
    zone (a daylight-saving gap or fold): an exact clock is never guessed. It also returns None
    for a moment before 1970-01-01 00:00 UTC: the shim refuses a negative instant inside ``tq``,
    where the error is only printed and ``tq`` would run on the real clock.
    """
    if not FORMAT.fullmatch(value):
        return None
    try:
        local = datetime.fromisoformat(value)
        tz = ZoneInfo(zone) if zone else UTC
    except (ValueError, ZoneInfoNotFoundError):
        return None
    first, second = local.replace(tzinfo=tz, fold=0), local.replace(tzinfo=tz, fold=1)
    if first.utcoffset() != second.utcoffset():
        return None
    seconds = int(first.timestamp())
    return seconds if seconds >= 0 else None
