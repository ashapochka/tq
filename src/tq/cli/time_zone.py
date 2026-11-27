"""Presentation layer: does the ``TZ`` variable name a time zone the system can read?

The C library quietly falls back to UTC for a ``TZ`` it does not understand, so a typo
would show wrong times without a word. ``unknown_time_zone`` lets ``cli.main`` say so.
"""

import re
import zoneinfo
from collections.abc import Mapping
from pathlib import Path

# A POSIX rule with an offset: "EST5EDT", "UTC-3", "<+03>-3".
_OFFSET_RULE = re.compile(r"^([A-Za-z]{3,}|<[A-Za-z0-9+-]+>)[+-]?\d{1,2}(:\d{2}){0,2}")


def unknown_time_zone(environ: Mapping[str, str]) -> str | None:
    """Find out whether ``TZ`` names something the system cannot read.

    Args:
        environ: The environment variables, normally ``os.environ``.

    Returns:
        The value of ``TZ`` as typed when it is neither a zone the system knows, an
        existing zone file, nor a POSIX rule with an offset; ``None`` when it is fine, not
        set, empty, or when the system has no zone database to judge by.
    """
    value = environ.get("TZ", "")
    name = value.removeprefix(":")
    if not name or _is_known(name) or _OFFSET_RULE.match(name):
        return None
    if not zoneinfo.available_timezones():
        return None
    return value


def _is_known(name: str) -> bool:
    """Say whether ``name`` is an existing zone file path or a zone the system loads."""
    if name.startswith("/") and Path(name).exists():
        return True
    try:
        zoneinfo.ZoneInfo(name)
    except (zoneinfo.ZoneInfoNotFoundError, ValueError):
        return False
    return True
