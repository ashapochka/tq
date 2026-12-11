"""Domain layer: the date part of a due time.

A date can be given as a day word (``today``, ``tomorrow``), a weekday name
(``fri``, ``friday``), a month name with a day (``nov 25``, ``25 nov``, optionally
followed by a four-digit year), or a year-first number (``2026-11-25``,
``2026/11/25``, ``2026.11.25``). The month and day take one or two digits
(``2027-1-5``); the year stays four digits.

Numeric dates that do not start with a four-digit year (``3/4``, ``03.04.2026``,
``11-25``) are refused rather than guessed.

Reading a date does not decide *which* day it is when the text leaves that open
(a weekday, or a month and day with no year): the three small result types below
keep what was said, and ``resolve`` picks the day against the current time.
"""

import re
from dataclasses import dataclass
from datetime import date, timedelta

from tq.domain.errors import AmbiguousDueError
from tq.domain.quoting import quoted

_MONTH_NAMES = [
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
]
_WEEKDAY_NAMES = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

_MONTHS = {
    **{name: number for number, name in enumerate(_MONTH_NAMES, start=1)},
    **{name[:3]: number for number, name in enumerate(_MONTH_NAMES, start=1)},
    "sept": 9,
}
_WEEKDAYS = {
    **{name: number for number, name in enumerate(_WEEKDAY_NAMES)},
    **{name[:3]: number for number, name in enumerate(_WEEKDAY_NAMES)},
    "tues": 1,
    "weds": 2,
    "thur": 3,
    "thurs": 3,
}

_YEAR_FIRST = re.compile(r"(\d{4})([-/.])(\d{1,2})\2(\d{1,2})")
_NUMERIC_WITHOUT_YEAR_FIRST = re.compile(r"\d{1,2}[/.-]\d{1,2}(?:[/.-]\d{2,4})?")
_DAY_NUMBER = re.compile(r"\d{1,2}")
_YEAR = re.compile(r"\d{4}")
_LEAP_YEAR = 2024  # a year in which every month-and-day pair exists


@dataclass(frozen=True)
class FixedDate:
    """A date that was named completely, such as ``tomorrow`` or ``2026-11-25``."""

    day: date


@dataclass(frozen=True)
class WeekdayDate:
    """A weekday name: the next such day.

    Attributes:
        weekday: 0 for Monday up to 6 for Sunday.
    """

    weekday: int


@dataclass(frozen=True)
class YearlessDate:
    """A month and day with no year: the next time that date comes round."""

    month: int
    day: int


DateSpec = FixedDate | WeekdayDate | YearlessDate


def parse_date_part(words: list[str], today: date) -> tuple[DateSpec | None, list[str]]:
    """Read a date from the front of the words, if there is one.

    Args:
        words: The words of a due text, normalized (lowercase).
        today: The current local date, needed for ``today`` and ``tomorrow``.

    Returns:
        The date and the words after it; or ``None`` and all the words,
        unchanged, if the text does not start with a date.

    Raises:
        AmbiguousDueError: If the first word is a numeric date that does not
            start with a four-digit year.
        ValueError: If the words name a date that does not exist, such as
            ``feb 30`` or ``2026-13-45``.
    """
    if not words:
        return None, words
    first = words[0]
    if (parsed := _single_word_date(first, today)) is not None:
        return parsed, words[1:]
    if _NUMERIC_WITHOUT_YEAR_FIRST.fullmatch(first):
        example = _next_31_january(today)
        raise AmbiguousDueError(
            f"{quoted(first)} is refused: a numeric date must start with a four-digit year. "
            f"Write YYYY-MM-DD or a month name, for example {example.isoformat()} or jan 31."
        )
    return _month_name_date(words)


def _next_31_january(today: date) -> date:
    """Return the first 31 January strictly after today, as an example that is always accepted.

    A same-day example would be refused as past after the default time.
    """
    this_year = date(today.year, 1, 31)
    return this_year if today < this_year else date(today.year + 1, 1, 31)


def _single_word_date(word: str, today: date) -> DateSpec | None:
    """Read a date that is one word: a day word, a weekday or a year-first number."""
    if word == "today":
        return FixedDate(today)
    if word == "tomorrow":
        return FixedDate(today + timedelta(days=1))
    if word in _WEEKDAYS:
        return WeekdayDate(_WEEKDAYS[word])
    if match := _YEAR_FIRST.fullmatch(word):
        return FixedDate(date(int(match.group(1)), int(match.group(3)), int(match.group(4))))
    return None


def _month_name_date(words: list[str]) -> tuple[DateSpec | None, list[str]]:
    """Read ``<month> <day>`` or ``<day> <month>``, with an optional four-digit year."""
    if len(words) < 2:
        return None, words
    first, second = words[0], words[1]
    if first in _MONTHS and _DAY_NUMBER.fullmatch(second):
        month, day = _MONTHS[first], int(second)
    elif _DAY_NUMBER.fullmatch(first) and second in _MONTHS:
        month, day = _MONTHS[second], int(first)
    else:
        return None, words
    rest = words[2:]
    if rest and _YEAR.fullmatch(rest[0]):
        return FixedDate(date(int(rest[0]), month, day)), rest[1:]
    date(_LEAP_YEAR, month, day)  # raises ValueError if the day never exists in that month
    return YearlessDate(month, day), rest
