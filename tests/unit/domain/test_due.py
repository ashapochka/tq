"""Tests of parse_due: the accepted due-time forms and their rules."""

import time
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.due import parse_due as parse_due_with
from tq.domain.errors import DueTimeError

# A Tuesday, 08:00 local time (the tests run in UTC; see conftest.py).
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)


def parse_due(text: str, now: datetime) -> datetime:
    """``parse_due`` with the configured settings."""
    return parse_due_with(text, now, configured_settings())


def utc(*args: int) -> datetime:
    return datetime(*args, tzinfo=UTC)


# --- relative offsets ------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "delta"),
    [
        ("+30m", timedelta(minutes=30)),
        ("+2h", timedelta(hours=2)),
        ("+1d", timedelta(days=1)),
        ("+90m", timedelta(minutes=90)),
        ("+10d", timedelta(days=10)),
    ],
)
def test_relative_offset_is_added_to_now(text: str, delta: timedelta) -> None:
    assert parse_due(text, NOW) == NOW + delta


@pytest.mark.parametrize("text", ["+0m", "+0h", "+0d"])
def test_zero_offset_is_rejected_as_not_in_the_future(text: str) -> None:
    with pytest.raises(DueTimeError, match="future"):
        parse_due(text, NOW)


@pytest.mark.parametrize("text", ["+-5m", "+5", "+m", "+5x", "5m", "+ 5m", "+1.5h"])
def test_malformed_offset_is_unrecognized(text: str) -> None:
    with pytest.raises(DueTimeError, match="YYYY-MM-DD HH:MM"):
        parse_due(text, NOW)


def test_absurdly_large_offset_is_an_error_not_a_crash() -> None:
    with pytest.raises(DueTimeError):
        parse_due("+999999999999d", NOW)


# --- absolute date and time ------------------------------------------------


def test_future_absolute_time_is_returned_in_utc() -> None:
    assert parse_due("2026-11-25 09:00", NOW) == utc(2026, 11, 25, 9, 0)
    assert parse_due("2026-11-25 09:00", NOW).utcoffset() == timedelta(0)


def test_past_absolute_time_is_rejected() -> None:
    with pytest.raises(DueTimeError, match="past"):
        parse_due("2020-01-01 09:00", NOW)


def test_absolute_time_equal_to_now_is_rejected() -> None:
    with pytest.raises(DueTimeError, match="future"):
        parse_due("2026-11-24 08:00", NOW)


@pytest.mark.parametrize(
    "text", ["2026-13-45 25:99", "2026-02-30 09:00", "2026-11-25 24:00", "2026-11-25 09:60"]
)
def test_impossible_date_or_time_is_rejected(text: str) -> None:
    with pytest.raises(DueTimeError, match="not a real"):
        parse_due(text, NOW)


# --- time of day -----------------------------------------------------------


def test_time_of_day_later_today_means_today() -> None:
    assert parse_due("09:00", NOW) == utc(2026, 11, 24, 9, 0)


def test_time_of_day_already_passed_means_tomorrow() -> None:
    later = NOW.replace(hour=10)
    assert parse_due("09:00", later) == utc(2026, 11, 25, 9, 0)


def test_time_of_day_exactly_now_means_tomorrow() -> None:
    assert parse_due("08:00", NOW) == utc(2026, 11, 25, 8, 0)


def test_time_of_day_one_minute_ahead_means_today() -> None:
    assert parse_due("08:01", NOW) == utc(2026, 11, 24, 8, 1)


def test_time_of_day_rolls_over_a_month_end() -> None:
    late = utc(2026, 11, 30, 22, 0)
    assert parse_due("07:30", late) == utc(2026, 12, 1, 7, 30)


@pytest.mark.parametrize("text", ["25:00", "12:60", "99:99"])
def test_impossible_time_of_day_is_rejected(text: str) -> None:
    with pytest.raises(DueTimeError, match="not a real"):
        parse_due(text, NOW)


# --- unrecognized text -----------------------------------------------------

ACCEPTED_FORMS = ["YYYY-MM-DD HH:MM", "+30m", "+2h", "+1d", "HH:MM"]


# "9:00" and a bare date such as "2026-11-25" were unrecognized in the first version;
# flexible-due-input made them valid. "tomorrow at 9" stays an error: a bare hour is
# not a time.
@pytest.mark.parametrize(
    "text", ["tomorrow at 9", "next friday", "", "   ", "9", "soon", "blah blah"]
)
def test_unrecognized_text_is_rejected_with_every_accepted_form_listed(text: str) -> None:
    with pytest.raises(DueTimeError) as caught:
        parse_due(text, NOW)
    for form in ACCEPTED_FORMS:
        assert form in str(caught.value)


def test_surrounding_whitespace_is_ignored() -> None:
    assert parse_due("  +2h \n", NOW) == NOW + timedelta(hours=2)


# --- time zones and the clock ----------------------------------------------


def test_naive_now_is_a_programming_error() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        parse_due("+1h", datetime(2026, 11, 24, 8, 0))


def test_now_in_another_zone_gives_the_same_moment() -> None:
    plus_three = timezone(timedelta(hours=3))
    assert parse_due("+2h", NOW.astimezone(plus_three)) == NOW + timedelta(hours=2)


@pytest.mark.skipif(
    not Path("/usr/share/zoneinfo/America/New_York").exists(), reason="no tz database"
)
def test_one_day_offset_keeps_the_wall_clock_time_across_a_daylight_saving_change(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    saturday_8am = datetime(2026, 3, 7, 8, 0).astimezone()  # the day before DST starts
    due = parse_due("+1d", saturday_8am)
    assert due.astimezone().strftime("%Y-%m-%d %H:%M") == "2026-03-08 08:00"
    assert due - saturday_8am == timedelta(hours=23)
