"""Tests of the date part: today, weekdays, month names, year-first dates, ambiguity."""

from datetime import date

import pytest

from tq.domain.due.dates import FixedDate, WeekdayDate, YearlessDate, parse_date_part
from tq.domain.errors import AmbiguousDueError, DueTimeError

TODAY = date(2026, 11, 24)  # a Tuesday


def one(word: str):
    """Parse a single word and return only the date, asserting nothing is left over."""
    parsed, rest = parse_date_part([word], TODAY)
    assert rest == []
    return parsed


# --- day words and weekdays ------------------------------------------------


def test_today_and_tomorrow_are_fixed_dates() -> None:
    assert one("today") == FixedDate(date(2026, 11, 24))
    assert one("tomorrow") == FixedDate(date(2026, 11, 25))


def test_tomorrow_rolls_over_month_and_year_ends() -> None:
    parsed, _ = parse_date_part(["tomorrow"], date(2026, 12, 31))
    assert parsed == FixedDate(date(2027, 1, 1))


@pytest.mark.parametrize(
    ("spellings", "weekday"),
    [
        (["mon", "monday"], 0),
        (["tue", "tues", "tuesday"], 1),
        (["wed", "weds", "wednesday"], 2),
        (["thu", "thur", "thurs", "thursday"], 3),
        (["fri", "friday"], 4),
        (["sat", "saturday"], 5),
        (["sun", "sunday"], 6),
    ],
)
def test_every_weekday_in_short_and_full_form(spellings: list[str], weekday: int) -> None:
    for word in spellings:
        assert one(word) == WeekdayDate(weekday)


# --- month names -----------------------------------------------------------


@pytest.mark.parametrize(
    ("words", "expected", "rest"),
    [
        (["dec", "15"], YearlessDate(12, 15), []),
        (["december", "15"], YearlessDate(12, 15), []),
        (["15", "dec"], YearlessDate(12, 15), []),
        (["15", "december"], YearlessDate(12, 15), []),
        (["jan", "5"], YearlessDate(1, 5), []),
        (["sept", "9"], YearlessDate(9, 9), []),
        (["feb", "29"], YearlessDate(2, 29), []),
        (["dec", "15", "10:00"], YearlessDate(12, 15), ["10:00"]),
        (["15", "dec", "10:00"], YearlessDate(12, 15), ["10:00"]),
        (["mar", "3", "2028"], FixedDate(date(2028, 3, 3)), []),
        (["3", "mar", "2028"], FixedDate(date(2028, 3, 3)), []),
        (["mar", "3", "2028", "14:00"], FixedDate(date(2028, 3, 3)), ["14:00"]),
    ],
)
def test_month_name_dates(words: list[str], expected: object, rest: list[str]) -> None:
    assert parse_date_part(words, TODAY) == (expected, rest)


@pytest.mark.parametrize(
    "words",
    [["feb", "30"], ["dec", "32"], ["dec", "0"], ["apr", "31"], ["feb", "29", "2027"]],
)
def test_month_and_day_that_do_not_exist_are_a_value_error(words: list[str]) -> None:
    with pytest.raises(ValueError, match=r"day|month"):
        parse_date_part(words, TODAY)


# --- year-first numeric dates ----------------------------------------------


@pytest.mark.parametrize("word", ["2026-11-25", "2026/11/25"])
def test_year_first_dates_with_dashes_or_slashes(word: str) -> None:
    assert one(word) == FixedDate(date(2026, 11, 25))


@pytest.mark.parametrize("word", ["2026-13-45", "2026-02-30", "2026-00-10", "2026/11/31"])
def test_year_first_dates_that_do_not_exist_are_a_value_error(word: str) -> None:
    with pytest.raises(ValueError, match=r"day|month"):
        parse_date_part([word], TODAY)


# --- ambiguous numeric dates -----------------------------------------------


@pytest.mark.parametrize(
    "word", ["3/4", "03.04.2026", "11-25", "5-3", "31.12", "1/2/26", "25/11/2026"]
)
def test_numeric_dates_with_unknown_order_are_refused(word: str) -> None:
    with pytest.raises(AmbiguousDueError) as caught:
        parse_date_part([word], TODAY)
    message = str(caught.value)
    assert message.startswith(f"'{word}' could be day-month or month-day.")
    assert "YYYY-MM-DD" in message
    assert "month name" in message


def test_the_ambiguity_error_is_a_due_time_error() -> None:
    assert issubclass(AmbiguousDueError, DueTimeError)


# --- things that are not dates ---------------------------------------------


@pytest.mark.parametrize(
    "words",
    [
        [],
        ["9am"],
        ["foo"],
        ["+2h"],
        ["dec"],
        ["15"],
        ["noon"],
        ["10:00"],
        ["next", "friday"],
        ["2026"],
    ],
)
def test_words_that_do_not_start_a_date_are_left_alone(words: list[str]) -> None:
    assert parse_date_part(words, TODAY) == (None, words)


def test_a_date_is_read_only_from_the_front() -> None:
    assert parse_date_part(["9am", "fri"], TODAY) == (None, ["9am", "fri"])
