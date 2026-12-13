"""Tests of parse_due as a whole: the forms, how they combine, and robustness."""

import random
import time
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from datetime import time as time_of_day

import pytest

from support.configuration import configured_settings
from tq.domain.due import ACCEPTED_FORMS_HELP
from tq.domain.due import longest_valid_prefix as longest_valid_prefix_with
from tq.domain.due import parse_due as parse_due_with
from tq.domain.errors import (
    AmbiguousDueError,
    DefaultTimePassedError,
    DueTimeError,
    DueTooFarError,
    UnrecognizedDueError,
)
from tq.domain.settings import Settings

# The cases below are written for a default time of nine o'clock; the other values are the
# configured ones.
SETTINGS = replace(configured_settings(), default_due_time=time_of_day(9, 0))
TUESDAY_8AM = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)


def parse_due(text: str, now: datetime, settings: Settings = SETTINGS) -> datetime:
    """``parse_due`` with the settings of this file unless a test gives its own."""
    return parse_due_with(text, now, settings)


def longest_valid_prefix(words: list[str], now: datetime) -> int:
    """``longest_valid_prefix`` with the settings of this file."""
    return longest_valid_prefix_with(words, now, SETTINGS)


def utc(*args: int) -> datetime:
    return datetime(*args, tzinfo=UTC)


# --- the examples from the specification -----------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("tomorrow 9am", utc(2026, 11, 25, 9, 0)),
        ("fri 17:30", utc(2026, 11, 27, 17, 30)),
        ("Friday 5pm", utc(2026, 11, 27, 17, 0)),
        ("fri", utc(2026, 11, 27, 9, 0)),
        ("tomorrow", utc(2026, 11, 25, 9, 0)),
        ("dec 15 10:00", utc(2026, 12, 15, 10, 0)),
        ("15 Dec 10:00", utc(2026, 12, 15, 10, 0)),
        ("jan 5", utc(2027, 1, 5, 9, 0)),
        ("mar 3 2028 14:00", utc(2028, 3, 3, 14, 0)),
        ("2027/03/05 14:00", utc(2027, 3, 5, 14, 0)),
        ("2027.03.05 14:00", utc(2027, 3, 5, 14, 0)),
        ("2027.03.05T14:00", utc(2027, 3, 5, 14, 0)),
        ("2027.03.05 9:30", utc(2027, 3, 5, 9, 30)),
        ("2027.03.05 5pm", utc(2027, 3, 5, 17, 0)),
        ("2027.03.05", utc(2027, 3, 5, 9, 0)),
        ("2027-03-05T14:00", utc(2027, 3, 5, 14, 0)),
        ("2027-03-05 9:30", utc(2027, 3, 5, 9, 30)),
        ("2027-03-05", utc(2027, 3, 5, 9, 0)),
        ("5:30pm", utc(2026, 11, 24, 17, 30)),
        ("12am", utc(2026, 11, 25, 0, 0)),
        ("12pm", utc(2026, 11, 24, 12, 0)),
        ("noon", utc(2026, 11, 24, 12, 0)),
        ("midnight", utc(2026, 11, 25, 0, 0)),
        ("+1h30m", TUESDAY_8AM + timedelta(minutes=90)),
        ("+1w", TUESDAY_8AM + timedelta(days=7)),
        ("in 2 hours", TUESDAY_8AM + timedelta(hours=2)),
        ("  TOMORROW    9AM ", utc(2026, 11, 25, 9, 0)),
        ("tomorrow at 9am", utc(2026, 11, 25, 9, 0)),
        ("fri@5pm", utc(2026, 11, 27, 17, 0)),
        ("2026-11-25 09:00", utc(2026, 11, 25, 9, 0)),  # the first-version form still works
        ("09:00", utc(2026, 11, 24, 9, 0)),
        ("+2h", TUESDAY_8AM + timedelta(hours=2)),
        ("today", utc(2026, 11, 24, 9, 0)),
    ],
)
def test_accepted_forms_from_a_tuesday_morning(text: str, expected: datetime) -> None:
    assert parse_due(text, TUESDAY_8AM) == expected


def test_same_weekday_ahead_and_passed() -> None:
    assert parse_due("mon 5pm", utc(2026, 11, 23, 8, 0)) == utc(2026, 11, 23, 17, 0)
    assert parse_due("mon 5pm", utc(2026, 11, 23, 18, 0)) == utc(2026, 11, 30, 17, 0)


def test_the_result_is_always_utc_and_aware() -> None:
    plus_three = timezone(timedelta(hours=3))
    result = parse_due("tomorrow 9am", TUESDAY_8AM.astimezone(plus_three))
    assert result.utcoffset() == timedelta(0)


# --- refusals --------------------------------------------------------------


@pytest.mark.parametrize("text", ["3/4 10:00", "03.04.2026", "11-25", "5-3", "31.12"])
def test_numeric_dates_without_a_year_first_are_refused_with_a_suggestion(text: str) -> None:
    word = text.split()[0]
    with pytest.raises(AmbiguousDueError) as caught:
        parse_due(text, TUESDAY_8AM)
    assert str(caught.value).startswith(
        f"'{word}' is refused: a numeric date must start with a four-digit year."
    )
    assert "month name" in str(caught.value)


@pytest.mark.parametrize(
    "text",
    ["9", "tomorrow at 9", "blah blah", "tomorrow 9am foo", "fri fri", "9am 10am", "next friday"],
)
def test_text_that_is_not_fully_understood_lists_the_accepted_forms(text: str) -> None:
    with pytest.raises(UnrecognizedDueError) as caught:
        parse_due(text, TUESDAY_8AM)
    assert ACCEPTED_FORMS_HELP in str(caught.value)


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("2027.01.31.", id="trailing-dot"),
        pytest.param("2027. 01. 31", id="spaces-after-dots"),
        pytest.param("2027.03-05 14:00", id="mixed-separators"),
        pytest.param("2027.01", id="year-and-month-only"),
        pytest.param("2027-1", id="year-and-one-digit-month-only"),
        pytest.param("2027-001-31", id="three-digit-month"),
        pytest.param("2027-01-031", id="three-digit-day"),
    ],
)
def test_year_first_forms_outside_the_rules_are_unrecognized(text: str) -> None:
    with pytest.raises(UnrecognizedDueError) as caught:
        parse_due(text, TUESDAY_8AM)
    assert str(caught.value).startswith(f"Unrecognized due time '{text}'. Use ")
    assert ACCEPTED_FORMS_HELP in str(caught.value)


def test_a_one_digit_minute_is_unrecognized() -> None:
    text = "2027-03-05 9:5"
    with pytest.raises(UnrecognizedDueError) as caught:
        parse_due(text, TUESDAY_8AM)
    assert str(caught.value).startswith(f"Unrecognized due time '{text}'. Use ")
    assert ACCEPTED_FORMS_HELP in str(caught.value)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("2027.1.31", utc(2027, 1, 31, 9, 0), id="dot-one-digit-month"),
        pytest.param("2027-01-5", utc(2027, 1, 5, 9, 0), id="mixed-widths"),
        pytest.param("2027.1.31 9:00", utc(2027, 1, 31, 9, 0), id="one-digit-parts-and-hour"),
        pytest.param("2027-3-5T9:30", utc(2027, 3, 5, 9, 30), id="one-digit-parts-joined-by-t"),
    ],
)
def test_year_first_dates_with_one_digit_parts_are_read(text: str, expected: datetime) -> None:
    assert parse_due(text, TUESDAY_8AM) == expected


def test_the_accepted_forms_text_says_leading_zeros_are_optional() -> None:
    assert ACCEPTED_FORMS_HELP.startswith(
        "YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day "
        "and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), "
    )


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("13pm", id="hour-13-with-pm"),
        pytest.param("13 pm", id="hour-13-with-spaced-pm"),
        pytest.param("2026-13-45 25:99", id="month-13-and-time-25-99"),
        pytest.param("feb 30", id="feb-30"),
        pytest.param("dec 32", id="dec-32"),
        pytest.param("2026-02-30", id="feb-30-iso"),
        pytest.param("2026-02-30 10:00", id="feb-30-iso-with-time"),
        pytest.param("2027.02.30", id="feb-30-dotted"),
        pytest.param("2027-2-30", id="feb-30-one-digit"),
        pytest.param("2027-1-0", id="day-0-one-digit"),
    ],
)
def test_a_date_or_time_that_does_not_exist_says_so_and_lists_the_forms(text: str) -> None:
    with pytest.raises(DueTimeError) as caught:
        parse_due(text, TUESDAY_8AM)
    assert str(caught.value) == (
        f"'{text}' is not a real date and time. Use {ACCEPTED_FORMS_HELP}."
    )


def test_an_unrecognized_value_with_an_apostrophe_is_quoted_in_single_quotes() -> None:
    with pytest.raises(UnrecognizedDueError) as caught:
        parse_due("don't", TUESDAY_8AM)
    assert str(caught.value) == f"Unrecognized due time 'don't'. Use {ACCEPTED_FORMS_HELP}."


def test_today_without_a_time_after_nine_says_nine_has_passed() -> None:
    with pytest.raises(DefaultTimePassedError) as caught:
        parse_due("today", utc(2026, 11, 24, 10, 0))
    assert str(caught.value) == "Today at 09:00 has already passed."


# --- am and pm as a separate word (D: spaced am/pm) --------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("12 PM", utc(2026, 11, 24, 12, 0)),
        ("tomorrow at 9 am", utc(2026, 11, 25, 9, 0)),
    ],
)
def test_am_and_pm_may_be_a_separate_word(text: str, expected: datetime) -> None:
    assert parse_due(text, TUESDAY_8AM) == expected


def test_a_month_day_followed_by_pm_is_not_read_as_a_time() -> None:
    with pytest.raises(UnrecognizedDueError):
        parse_due("dec 5 pm", TUESDAY_8AM)


# --- the end of the calendar (D-04) ------------------------------------------

TOO_FAR = f"is too far in the future; {SETTINGS.command} accepts due times before 31 Dec 9999."


def test_the_too_far_message_names_the_command_of_the_settings() -> None:
    settings = replace(SETTINGS, command="tqx")
    with pytest.raises(DueTooFarError) as caught:
        parse_due("+99999999d", TUESDAY_8AM, settings)
    assert str(caught.value) == (
        "'+99999999d' is too far in the future; tqx accepts due times before 31 Dec 9999."
    )


def test_a_date_without_a_time_gets_the_default_time_of_the_settings() -> None:
    settings = replace(SETTINGS, default_due_time=time_of_day(14, 15))
    assert parse_due("tomorrow", TUESDAY_8AM, settings) == utc(2026, 11, 25, 14, 15)
    assert parse_due("2027-03-05", TUESDAY_8AM, settings) == utc(2027, 3, 5, 14, 15)


def test_the_default_time_that_has_passed_is_the_one_of_the_settings() -> None:
    settings = replace(SETTINGS, default_due_time=time_of_day(7, 30))
    with pytest.raises(DefaultTimePassedError) as caught:
        parse_due("today", TUESDAY_8AM, settings)
    assert str(caught.value) == "Today at 07:30 has already passed."


@pytest.mark.parametrize(
    ("typed", "shown"),
    [
        pytest.param("9999-12-31 23:59", "9999-12-31 23:59", id="last-minute-of-31-dec"),
        pytest.param("9999-12-31 00:00", "9999-12-31 00:00", id="first-minute-of-31-dec"),
        pytest.param("+99999999d", "+99999999d", id="offset-beyond-the-last-date"),
        pytest.param("  +99999999d ", "+99999999d", id="shown-without-surrounding-spaces"),
        pytest.param(
            "+999999999999999999d", "+999999999999999999d", id="offset-too-large-for-a-day-count"
        ),
    ],
)
def test_a_due_time_on_or_after_31_december_9999_is_too_far(typed: str, shown: str) -> None:
    with pytest.raises(DueTooFarError) as caught:
        parse_due(typed, TUESDAY_8AM)
    assert str(caught.value) == f"'{shown}' {TOO_FAR}"


def test_the_last_minute_before_31_december_9999_is_accepted() -> None:
    assert parse_due("9999-12-30 23:59", TUESDAY_8AM) == utc(9999, 12, 30, 23, 59)


def test_the_limit_is_judged_on_the_local_date(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TZ", "Etc/GMT-3")  # UTC+03:00: 23:30 UTC on 30 Dec is 02:30 on 31 Dec
    time.tzset()
    try:
        with pytest.raises(DueTooFarError):
            parse_due("+2h", utc(9999, 12, 30, 21, 30))
    finally:
        monkeypatch.undo()
        time.tzset()


@pytest.mark.parametrize("zone", ["UTC", "Europe/Berlin", "Etc/GMT+12"])
def test_a_date_in_year_1_is_in_the_past_not_too_far(
    zone: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    text = shown = "0001-01-01 00:30"  # the message shows the date as typed
    monkeypatch.setenv("TZ", zone)
    time.tzset()
    try:
        with pytest.raises(DueTimeError) as caught:
            parse_due(text, TUESDAY_8AM)
    finally:
        monkeypatch.undo()
        time.tzset()
    assert not isinstance(caught.value, DueTooFarError)
    assert str(caught.value) == (
        f"The due time {shown} is in the past or now. It must be in the future."
    )


@pytest.mark.parametrize("text", ["+0m", "in 0 hours", "2020-01-01 09:00", "2020-01-01"])
def test_moments_that_are_not_in_the_future_are_refused(text: str) -> None:
    with pytest.raises(DueTimeError, match="future"):
        parse_due(text, TUESDAY_8AM)


def test_the_accepted_forms_mention_every_family() -> None:
    for fragment in ("YYYY-MM-DD HH:MM", "+30m", "+2h", "+1d", "HH:MM", "tomorrow", "in 2 hours"):
        assert fragment in ACCEPTED_FORMS_HELP


# --- finding the part of a text that is a due time -------------------------


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        pytest.param(["tomorrow", "9am", "call", "dentist"], 2, id="date-and-time-then-title"),
        pytest.param(["fri", "call"], 1, id="date-then-title"),
        # "tomorrow" alone is valid; only proper prefixes count
        pytest.param(["tomorrow", "9am"], 1, id="whole-text-is-not-a-proper-prefix"),
        pytest.param(["tomorrow"], 0, id="single-word-has-no-proper-prefix"),
        pytest.param(["blah", "blah"], 0, id="no-due-words"),
        pytest.param(["tomorrow", "foo", "bar"], 1, id="date-then-unknown-words"),
        pytest.param([], 0, id="no-words"),
    ],
)
def test_longest_valid_prefix_counts_the_leading_words_that_are_a_due_time(
    words: list[str], expected: int
) -> None:
    assert longest_valid_prefix(words, TUESDAY_8AM) == expected


# --- robustness ------------------------------------------------------------

VOCABULARY = [
    "today",
    "tomorrow",
    "mon",
    "tue",
    "wed",
    "thu",
    "fri",
    "sat",
    "sun",
    "monday",
    "friday",
    "jan",
    "feb",
    "mar",
    "apr",
    "may",
    "jun",
    "jul",
    "aug",
    "sep",
    "sept",
    "oct",
    "nov",
    "dec",
    "december",
    "noon",
    "midnight",
    "at",
    "in",
    "am",
    "pm",
    "9",
    "9am",
    "5pm",
    "12am",
    "12pm",
    "5:30pm",
    "17:30",
    "9:00",
    "25:99",
    "0:00",
    "24:00",
    "1",
    "2",
    "15",
    "31",
    "32",
    "0",
    "2026",
    "2027",
    "2028",
    "2100",
    "+1h",
    "+30m",
    "+1d",
    "+1w",
    "+0m",
    "+1h30m",
    "2026-11-25",
    "2026/11/25",
    "2026-13-45",
    "2026-02-30",
    "3/4",
    "03.04.2026",
    "11-25",
    "5-3",
    "hours",
    "days",
    "weeks",
    "minutes",
    "@",
    "-",
    "+",
    "/",
    ".",
    ":",
    "T",
    "t",
]


def _random_text(generator: random.Random) -> str:
    pieces = []
    for _ in range(generator.randint(0, 5)):
        if generator.random() < 0.8:
            pieces.append(generator.choice(VOCABULARY))
        else:
            length = generator.randint(1, 8)
            pieces.append("".join(chr(generator.randint(32, 126)) for _ in range(length)))
    return generator.choice([" ", "  ", "@", ""]).join(pieces)


def test_random_text_gives_a_future_utc_moment_or_a_due_time_error_and_nothing_else() -> None:
    generator = random.Random(20261124)  # fixed seed: the same 3,000 inputs every run
    accepted = 0
    for _ in range(3000):
        text = _random_text(generator)
        try:
            result = parse_due(text, TUESDAY_8AM)
        except DueTimeError:
            continue
        accepted += 1
        assert result.tzinfo is not None
        assert result.utcoffset() == timedelta(0)
        assert result > TUESDAY_8AM, text
    assert accepted > 100  # the vocabulary is rich enough that many inputs really parse
