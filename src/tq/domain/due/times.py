"""Domain layer: due times of day, such as ``09:00``, ``9:30``, ``5:30pm`` or ``noon``.

Understood forms (after normalization, so lowercase):

* 24-hour clock: ``17:30``, ``9:30``;
* 12-hour clock: ``9am``, ``5:30pm`` (``12am`` is midnight, ``12pm`` is noon);
* the words ``noon`` and ``midnight``.

A bare hour with no minutes and no ``am``/``pm`` (``9``) is deliberately not a
time: it could be a day of the month or a count.
"""

import re
from datetime import time

_CLOCK = re.compile(r"(\d{1,2}):(\d{2})(am|pm)?")
_HOUR_WITH_MERIDIEM = re.compile(r"(\d{1,2})(am|pm)")
_NAMED = {"noon": time(12, 0), "midnight": time(0, 0)}


def parse_time_part(words: list[str]) -> tuple[time | None, list[str]]:
    """Read a time of day from the first word, if it is one.

    Args:
        words: The remaining words of a due text, normalized.

    Returns:
        The time and the words after it; or ``None`` and all the words, unchanged,
        if the first word is not a time.

    Raises:
        ValueError: If the first word looks like a time but is not a real one,
            such as ``25:00`` or ``13pm``.
    """
    if not words:
        return None, words
    word = words[0]
    if word in _NAMED:
        return _NAMED[word], words[1:]
    match = _CLOCK.fullmatch(word)
    if match:
        return _clock_time(int(match.group(1)), int(match.group(2)), match.group(3)), words[1:]
    match = _HOUR_WITH_MERIDIEM.fullmatch(word)
    if match:
        return _clock_time(int(match.group(1)), 0, match.group(2)), words[1:]
    return None, words


def _clock_time(hour: int, minute: int, meridiem: str | None) -> time:
    """Build a time from clock digits, applying ``am``/``pm`` when given."""
    if meridiem is not None:
        if not 1 <= hour <= 12:
            raise ValueError(f"{hour} is not an hour on a 12-hour clock (not a real time)")
        hour = hour % 12 + (12 if meridiem == "pm" else 0)
    return time(hour, minute)  # raises ValueError for 25:00 or 12:60
