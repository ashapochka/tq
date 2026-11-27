"""Test helper: turn the due-time phrases used in Gherkin into exact moments.

Scenarios say things like "Wednesday at 09:00" or "5 January 2027 at 09:00".
``expected_due`` reads those phrases against the scenario's local date.
"""

import re
from datetime import date, datetime, time, timedelta

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]

_WEEKDAY_PATTERN = "|".join(WEEKDAYS)
_MONTH_PATTERN = "|".join(MONTHS)


def at(day: date, hour: int, minute: int) -> datetime:
    """The local wall-clock time on ``day``, as a timezone-aware datetime."""
    return datetime.combine(day, time(hour, minute)).astimezone()


def expected_due(phrase: str, today: date) -> datetime:
    """Resolve a phrase from a scenario into the moment it means.

    Supported phrases (``HH:MM`` is 24-hour local time):

    * ``2026-11-25 09:00 local time``
    * ``today at HH:MM`` and ``tomorrow at HH:MM``
    * ``Friday at HH:MM`` (the first such weekday from today on, today included),
      optionally followed by ``of the same week``
    * ``next Monday at HH:MM`` (the first such weekday after today)
    * ``15 December 2026 at HH:MM``, with an optional weekday before the day
      (``Monday 30 November 2026 at 09:00``) and an optional ``local time`` at the end

    Args:
        phrase: The wording used in the scenario.
        today: The scenario's local date.

    Returns:
        The expected due moment.

    Raises:
        AssertionError: If the phrase is not one of the supported shapes.
    """
    if match := re.fullmatch(r"(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2}) local time", phrase):
        year, month, day, hour, minute = (int(group) for group in match.groups())
        return at(date(year, month, day), hour, minute)
    if match := re.fullmatch(r"(today|tomorrow) at (\d{2}):(\d{2})", phrase):
        shift = 1 if match.group(1) == "tomorrow" else 0
        return at(today + timedelta(days=shift), int(match.group(2)), int(match.group(3)))
    pattern = rf"(next )?({_WEEKDAY_PATTERN}) at (\d{{2}}):(\d{{2}})(?: of the same week)?"
    if match := re.fullmatch(pattern, phrase):
        start = today + timedelta(days=1 if match.group(1) else 0)
        ahead = (WEEKDAYS.index(match.group(2)) - start.weekday()) % 7
        return at(start + timedelta(days=ahead), int(match.group(3)), int(match.group(4)))
    pattern = (
        rf"(?:(?:{_WEEKDAY_PATTERN}) )?(\d{{1,2}}) ({_MONTH_PATTERN}) (\d{{4}}) "
        r"at (\d{2}):(\d{2})(?: local time)?"
    )
    if match := re.fullmatch(pattern, phrase):
        day = date(int(match.group(3)), MONTHS.index(match.group(2)) + 1, int(match.group(1)))
        return at(day, int(match.group(4)), int(match.group(5)))
    raise AssertionError(f"cannot understand the expected due time: {phrase!r}")
