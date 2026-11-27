"""Application layer: does the ``TZ`` variable name a time zone the system can read?

The C library quietly falls back to UTC for a ``TZ`` it does not understand, so a typo
would show wrong times without a word. ``unknown_time_zone`` lets ``cli.main`` say so.
"""

import re

from tq.storage.environment import Environment
from tq.storage.zone_database import ZoneDatabase

# A POSIX rule with an offset: "EST5EDT", "UTC-3", "<+03>-3".
_OFFSET_RULE = re.compile(r"^([A-Za-z]{3,}|<[A-Za-z0-9+-]+>)[+-]?\d{1,2}(:\d{2}){0,2}")


def unknown_time_zone() -> str | None:
    """Find out whether the ``TZ`` of this process names something the system cannot read.

    Returns:
        The value of ``TZ`` as typed when it is unknown (see ``judge_time_zone``); ``None``
        when it is fine, not set, empty, or when the system has no zone database.
    """
    return judge_time_zone(Environment.of_this_process().time_zone(), ZoneDatabase())


def judge_time_zone(value: str, zones: ZoneDatabase) -> str | None:
    """Judge a ``TZ`` value.

    Args:
        value: The value of ``TZ`` as set (``""`` when not set).
        zones: The system's time zone database.

    Returns:
        ``value`` as typed when it is neither a zone the system knows, an existing zone
        file, nor a POSIX rule with an offset; ``None`` when it is fine, empty, or when the
        system has no zones to judge by.
    """
    name = value.removeprefix(":")
    if not name or zones.knows(name) or _OFFSET_RULE.match(name):
        return None
    if not zones.has_zones():
        return None
    return value
