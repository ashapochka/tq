"""Domain layer: working out the one moment a due time means.

The date part and the time part of a due text are read separately (see
``dates`` and ``times``); this module combines them against the current time.
The rules, in short:

* a time of day alone means its next occurrence (today if still ahead, else tomorrow);
* a date with no time gets the default due time, passed in;
* a weekday means the first such day, today included, whose moment is still ahead;
* a month and day with no year means the next time that date comes round;
* a fully named date in the past is refused.
"""

import calendar
from datetime import date, datetime, time, timedelta

from tq.domain.due.dates import DateSpec, FixedDate, WeekdayDate, YearlessDate
from tq.domain.errors import DefaultTimePassedError, DueTimeError

DISPLAY_FORMAT = "%Y-%m-%d %H:%M"
"""How a moment is written inside error messages."""

_DAYS_PER_WEEK = 7
_YEARS_TO_SEARCH = 9  # enough to get past the longest gap between leap years (2096 to 2104)


def require_future(due: datetime, now: datetime) -> None:
    """Refuse a due time that is not strictly after now.

    Args:
        due: The due moment, timezone-aware.
        now: The current time, timezone-aware.

    Raises:
        DueTimeError: If ``due`` is now or earlier.
    """
    if due <= now:
        shown = due.strftime(DISPLAY_FORMAT)
        raise DueTimeError(f"The due time {shown} is in the past or now. It must be in the future.")


def resolve(
    date_part: DateSpec | None,
    time_of_day: time | None,
    local_now: datetime,
    default_time: time,
) -> datetime:
    """Combine a date part and a time part into one moment strictly after now.

    Args:
        date_part: The date that was named, or ``None`` if only a time was given.
        time_of_day: The time that was named, or ``None`` if only a date was given.
        local_now: The current time in the local time zone.
        default_time: The time of day used when a date is named without a time.

    Returns:
        The moment, in the local time zone. Daylight-saving changes are handled
        by building the moment from the wall-clock time.

    Raises:
        ValueError: If neither part is given (a programming error).
        DueTimeError: If a fully named date and time is not in the future, or if
            ``today`` was given without a time and the default time has passed.
    """
    if date_part is None:
        if time_of_day is None:
            raise ValueError("resolve needs a date or a time")
        return _next_time_of_day(time_of_day, local_now)
    wanted = default_time if time_of_day is None else time_of_day
    if isinstance(date_part, FixedDate):
        return _fixed(date_part.day, wanted, time_of_day is None, local_now)
    if isinstance(date_part, WeekdayDate):
        return _next_weekday(date_part.weekday, wanted, local_now)
    return _next_month_and_day(date_part, wanted, local_now)


def _at(day: date, wanted: time) -> datetime:
    """The local moment on ``day`` at ``wanted`` (wall-clock time in the system zone).

    Raises:
        OverflowError: If the moment, in UTC, falls past what ``datetime`` can hold, in year
            9999. (``astimezone`` reports that as ``ValueError``, which elsewhere means a
            date that does not exist.)
        DueTimeError: If the moment falls before year 1: the date is in the past.
    """
    try:
        return datetime.combine(day, wanted).astimezone()
    except ValueError as error:
        if day.year == datetime.max.year:
            raise OverflowError("the moment is outside the supported years") from error
        # Year 1: the UTC moment is before year 1, so the date is in the past.
        raise DueTimeError(
            f"The due time {day.isoformat()} {wanted:%H:%M} is in the past or now. "
            "It must be in the future."
        ) from error


def _next_time_of_day(wanted: time, local_now: datetime) -> datetime:
    """The next moment the local clock shows ``wanted``, strictly after now."""
    today = _at(local_now.date(), wanted)
    if today > local_now:
        return today
    return _at(local_now.date() + timedelta(days=1), wanted)


def _fixed(day: date, wanted: time, time_was_defaulted: bool, local_now: datetime) -> datetime:
    """A fully named date: it must be ahead of now."""
    moment = _at(day, wanted)
    if time_was_defaulted and day == local_now.date() and moment <= local_now:
        raise DefaultTimePassedError(wanted)
    require_future(moment, local_now)
    return moment


def _next_weekday(weekday: int, wanted: time, local_now: datetime) -> datetime:
    """The first day with this weekday, today included, whose moment is still ahead."""
    today = local_now.date()
    day = today + timedelta(days=(weekday - today.weekday()) % _DAYS_PER_WEEK)
    moment = _at(day, wanted)
    if moment > local_now:
        return moment
    return _at(day + timedelta(days=_DAYS_PER_WEEK), wanted)


def _next_month_and_day(spec: YearlessDate, wanted: time, local_now: datetime) -> datetime:
    """The next time this month and day come round, skipping years where it does not exist."""
    years = range(local_now.year, local_now.year + _YEARS_TO_SEARCH)
    candidates = (
        _at(date(year, spec.month, spec.day), wanted)
        for year in years
        if calendar.monthrange(year, spec.month)[1] >= spec.day
    )
    return next(moment for moment in candidates if moment > local_now)
