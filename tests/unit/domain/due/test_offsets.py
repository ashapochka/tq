"""Tests of offsets from now: +30m, +1h30m, +1w, in 2 hours."""

from datetime import datetime, timedelta, timezone

import pytest

from tq.domain.due.offsets import parse_offset

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    ("text", "delta"),
    [
        ("+30m", timedelta(minutes=30)),
        ("+2h", timedelta(hours=2)),
        ("+1d", timedelta(days=1)),
        ("+1w", timedelta(weeks=1)),
        ("+2w", timedelta(weeks=2)),
        ("+1h30m", timedelta(hours=1, minutes=30)),
        ("+2d3h", timedelta(days=2, hours=3)),
        ("+1w2d", timedelta(days=9)),
        ("+90m", timedelta(minutes=90)),
        ("in 2 hours", timedelta(hours=2)),
        ("in 1 hour", timedelta(hours=1)),
        ("in 1 day", timedelta(days=1)),
        ("in 3 days", timedelta(days=3)),
        ("in 90 minutes", timedelta(minutes=90)),
        ("in 1 minute", timedelta(minutes=1)),
        ("in 2 weeks", timedelta(weeks=2)),
        ("in 1 week", timedelta(weeks=1)),
        ("in 45 mins", timedelta(minutes=45)),
        ("in 2 hrs", timedelta(hours=2)),
    ],
)
def test_offsets_are_added_to_now(text: str, delta: timedelta) -> None:
    assert parse_offset(text, NOW) == NOW + delta


@pytest.mark.parametrize("text", ["+0m", "+0h", "+0d", "+0w", "in 0 hours"])
def test_a_zero_offset_is_understood_and_means_now(text: str) -> None:
    # Refusing "now" is the job of the final future check, not of this reader.
    assert parse_offset(text, NOW) == NOW


@pytest.mark.parametrize(
    "text",
    [
        "+h", "+5", "+5x", "5m", "+ 5m", "+1.5h", "+-5m", "in", "in 2", "in two hours",
        "in 2 fortnights", "2 hours", "in  2 hours x", "tomorrow", "09:00", "",
    ],
)  # fmt: skip
def test_text_that_is_not_an_offset_is_left_alone(text: str) -> None:
    assert parse_offset(text, NOW) is None


def test_days_and_weeks_keep_the_wall_clock_time_hours_and_minutes_do_not(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import time
    from pathlib import Path

    if not Path("/usr/share/zoneinfo/America/New_York").exists():
        pytest.skip("no tz database")
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    saturday_8am = datetime(2026, 3, 7, 8, 0).astimezone()  # DST starts the next night

    next_day = parse_offset("+1d", saturday_8am)
    next_week = parse_offset("+1w", saturday_8am)
    in_24_hours = parse_offset("+24h", saturday_8am)

    assert next_day is not None
    assert next_day.strftime("%Y-%m-%d %H:%M") == "2026-03-08 08:00"
    assert next_day - saturday_8am == timedelta(hours=23)
    assert next_week is not None
    assert next_week.strftime("%Y-%m-%d %H:%M") == "2026-03-14 08:00"
    assert in_24_hours == saturday_8am + timedelta(hours=24)


def test_an_offset_too_large_to_represent_raises_overflow() -> None:
    with pytest.raises(OverflowError):
        parse_offset("+999999999999d", NOW)
