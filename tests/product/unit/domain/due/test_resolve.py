"""Tests of resolution: turning a date part and a time part into one moment."""

import time as clock
from datetime import UTC, date, datetime, time
from pathlib import Path

import pytest

from tq.domain.due.dates import FixedDate, WeekdayDate, YearlessDate
from tq.domain.due.resolve import require_future
from tq.domain.due.resolve import resolve as resolve_with
from tq.domain.errors import DefaultTimePassedError, DueTimeError

NINE = time(9, 0)  # the default time these cases are written for; it is passed in, not read


def resolve(
    date_part: FixedDate | WeekdayDate | YearlessDate | None,
    time_of_day: time | None,
    local_now: datetime,
    default_time: time = NINE,
) -> datetime:
    """``resolve`` with the default time of day given, nine o'clock unless a test says otherwise."""
    return resolve_with(date_part, time_of_day, local_now, default_time)


def local(*args: int) -> datetime:
    """A moment in the test's local time zone (UTC; see conftest.py)."""
    return datetime(*args, tzinfo=UTC)


TUESDAY_8AM = local(2026, 11, 24, 8, 0)
MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY, SATURDAY, SUNDAY = range(7)


def test_a_date_without_a_time_gets_the_default_time_that_is_given() -> None:
    fixed = FixedDate(date(2026, 11, 25))
    assert resolve(fixed, None, TUESDAY_8AM, time(14, 15)) == local(2026, 11, 25, 14, 15)
    assert resolve(WeekdayDate(FRIDAY), None, TUESDAY_8AM, time(14, 15)) == local(
        2026, 11, 27, 14, 15
    )
    assert resolve(YearlessDate(1, 5), None, TUESDAY_8AM, time(14, 15)) == local(2027, 1, 5, 14, 15)


def test_the_default_time_that_has_passed_today_is_the_one_given() -> None:
    now = local(2026, 11, 24, 15, 0)
    with pytest.raises(DefaultTimePassedError) as caught:
        resolve(FixedDate(date(2026, 11, 24)), None, now, time(14, 15))
    assert caught.value.default_time == time(14, 15)
    assert resolve(FixedDate(date(2026, 11, 24)), None, now, time(16, 0)) == local(
        2026, 11, 24, 16, 0
    )


# --- a time of day alone ---------------------------------------------------


@pytest.mark.parametrize(
    ("now", "wanted", "expected"),
    [
        (TUESDAY_8AM, time(9, 0), local(2026, 11, 24, 9, 0)),  # later today
        (TUESDAY_8AM, time(8, 1), local(2026, 11, 24, 8, 1)),  # one minute ahead
        (TUESDAY_8AM, time(8, 0), local(2026, 11, 25, 8, 0)),  # exactly now: tomorrow
        (TUESDAY_8AM, time(7, 0), local(2026, 11, 25, 7, 0)),  # already passed: tomorrow
        (local(2026, 11, 30, 22, 0), time(7, 30), local(2026, 12, 1, 7, 30)),  # month end
        (local(2026, 12, 31, 22, 0), time(0, 0), local(2027, 1, 1, 0, 0)),  # year end
    ],
)
def test_a_time_of_day_alone_means_its_next_occurrence(
    now: datetime, wanted: time, expected: datetime
) -> None:
    assert resolve(None, wanted, now) == expected


def test_neither_a_date_nor_a_time_is_a_programming_error() -> None:
    with pytest.raises(ValueError, match="date or a time"):
        resolve(None, None, TUESDAY_8AM)


# --- a fixed date ----------------------------------------------------------


def test_a_fixed_date_with_a_time() -> None:
    assert resolve(FixedDate(date(2026, 11, 25)), time(14, 30), TUESDAY_8AM) == local(
        2026, 11, 25, 14, 30
    )


def test_a_fixed_date_without_a_time_gets_the_default_time() -> None:
    assert resolve(FixedDate(date(2026, 11, 25)), None, TUESDAY_8AM) == local(2026, 11, 25, 9, 0)


def test_a_fixed_date_and_time_in_the_past_is_refused() -> None:
    with pytest.raises(DueTimeError, match="past"):
        resolve(FixedDate(date(2020, 1, 1)), time(9, 0), TUESDAY_8AM)


PAST_SENTENCE = "The due time 0999-01-01 09:00 is in the past or now. It must be in the future."


def test_require_future_writes_the_year_with_four_digits() -> None:
    with pytest.raises(DueTimeError) as caught:
        require_future(local(999, 1, 1, 9, 0), TUESDAY_8AM)
    assert str(caught.value) == PAST_SENTENCE


def test_resolve_writes_a_past_year_with_four_digits() -> None:
    with pytest.raises(DueTimeError) as caught:
        resolve(FixedDate(date(999, 1, 1)), time(9, 0), TUESDAY_8AM)
    assert str(caught.value) == PAST_SENTENCE


def test_today_with_a_time_that_has_passed_is_refused() -> None:
    with pytest.raises(DueTimeError, match="past"):
        resolve(FixedDate(date(2026, 11, 24)), time(7, 0), TUESDAY_8AM)


def test_today_without_a_time_works_while_the_default_time_is_ahead() -> None:
    assert resolve(FixedDate(date(2026, 11, 24)), None, TUESDAY_8AM) == local(2026, 11, 24, 9, 0)


def test_today_without_a_time_after_the_default_time_says_a_time_is_needed() -> None:
    ten_am = local(2026, 11, 24, 10, 0)
    with pytest.raises(DefaultTimePassedError) as caught:
        resolve(FixedDate(date(2026, 11, 24)), None, ten_am)
    assert str(caught.value) == "Today at 09:00 has already passed."
    assert caught.value.default_time == time(9, 0)


def test_today_with_a_time_given_after_it_passed_is_the_ordinary_past_error() -> None:
    with pytest.raises(DueTimeError) as caught:
        resolve(FixedDate(date(2026, 11, 24)), time(8, 0), local(2026, 11, 24, 10, 0))
    assert not isinstance(caught.value, DefaultTimePassedError)
    assert "past" in str(caught.value)


def test_a_past_date_without_a_time_gets_the_ordinary_past_error() -> None:
    with pytest.raises(DueTimeError, match="past"):
        resolve(FixedDate(date(2026, 11, 20)), None, TUESDAY_8AM)


# --- a weekday -------------------------------------------------------------


@pytest.mark.parametrize(
    ("now", "weekday", "wanted", "expected"),
    [
        (TUESDAY_8AM, FRIDAY, time(17, 30), local(2026, 11, 27, 17, 30)),  # later this week
        (TUESDAY_8AM, FRIDAY, None, local(2026, 11, 27, 9, 0)),  # default time
        (TUESDAY_8AM, TUESDAY, time(17, 0), local(2026, 11, 24, 17, 0)),  # today, still ahead
        (TUESDAY_8AM, TUESDAY, time(7, 0), local(2026, 12, 1, 7, 0)),  # today, passed: next week
        (TUESDAY_8AM, TUESDAY, time(8, 0), local(2026, 12, 1, 8, 0)),  # exactly now: next week
        (TUESDAY_8AM, MONDAY, time(9, 0), local(2026, 11, 30, 9, 0)),  # next Monday
        (local(2026, 11, 24, 10, 0), TUESDAY, None, local(2026, 12, 1, 9, 0)),  # default passed
        (local(2026, 11, 23, 18, 0), MONDAY, time(17, 0), local(2026, 11, 30, 17, 0)),
        (local(2026, 11, 28, 8, 0), WEDNESDAY, time(9, 0), local(2026, 12, 2, 9, 0)),  # month end
    ],
)
def test_a_weekday_means_the_first_such_day_whose_moment_is_still_ahead(
    now: datetime, weekday: int, wanted: time | None, expected: datetime
) -> None:
    assert resolve(WeekdayDate(weekday), wanted, now) == expected


# --- a month and day with no year ------------------------------------------


@pytest.mark.parametrize(
    ("now", "month", "day", "wanted", "expected"),
    [
        pytest.param(
            TUESDAY_8AM, 12, 15, time(10, 0), local(2026, 12, 15, 10, 0), id="later this year"
        ),
        pytest.param(
            TUESDAY_8AM, 1, 5, None, local(2027, 1, 5, 9, 0), id="already passed: next year"
        ),
        pytest.param(
            TUESDAY_8AM, 11, 24, time(17, 0), local(2026, 11, 24, 17, 0), id="today, still ahead"
        ),
        pytest.param(
            TUESDAY_8AM,
            11,
            24,
            time(7, 0),
            local(2027, 11, 24, 7, 0),
            id="today, passed: next year",
        ),
        pytest.param(TUESDAY_8AM, 2, 29, time(9, 0), local(2028, 2, 29, 9, 0), id="next leap year"),
        pytest.param(
            local(2097, 3, 1, 8, 0),
            2,
            29,
            None,
            local(2104, 2, 29, 9, 0),
            id="2100 is not a leap year",
        ),
        pytest.param(
            local(2096, 3, 1, 8, 0),
            2,
            29,
            None,
            local(2104, 2, 29, 9, 0),
            id="from 2096 the next leap day is 2104, the longest gap",
        ),
    ],
)
def test_a_month_and_day_without_a_year_means_the_next_time_it_comes_round(
    now: datetime, month: int, day: int, wanted: time | None, expected: datetime
) -> None:
    assert resolve(YearlessDate(month, day), wanted, now) == expected


# --- daylight-saving time --------------------------------------------------


@pytest.mark.skipif(
    not Path("/usr/share/zoneinfo/America/New_York").exists(), reason="no tz database"
)
def test_the_wall_clock_time_is_kept_across_a_daylight_saving_change(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TZ", "America/New_York")
    clock.tzset()
    saturday_8am = datetime(2026, 3, 7, 8, 0).astimezone()  # DST starts that night

    sunday = resolve(FixedDate(date(2026, 3, 8)), time(8, 0), saturday_8am)

    assert sunday.strftime("%Y-%m-%d %H:%M") == "2026-03-08 08:00"
    assert sunday.utcoffset() != saturday_8am.utcoffset()
