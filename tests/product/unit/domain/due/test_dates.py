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


@pytest.mark.parametrize("word", ["2026-11-25", "2026/11/25", "2026.11.25"])
def test_year_first_dates_with_any_one_separator(word: str) -> None:
    assert one(word) == FixedDate(date(2026, 11, 25))


@pytest.mark.parametrize(
    "word",
    [
        pytest.param("2027.01-31", id="dot-then-dash"),
        pytest.param("2027/01.31", id="slash-then-dot"),
        pytest.param("2027.01", id="year-and-month-only"),
        pytest.param("2027.01.31.", id="trailing-dot"),
        pytest.param("2027-1", id="year-and-one-digit-month-only"),
        pytest.param("2027-001-31", id="three-digit-month"),
        pytest.param("2027-01-031", id="three-digit-day"),
        pytest.param("2027-1.31", id="one-digit-parts-mixed-separators"),
    ],
)
def test_year_first_forms_outside_the_rules_read_as_no_date(word: str) -> None:
    assert parse_date_part([word], TODAY) == (None, [word])


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        pytest.param("2027.1.31", date(2027, 1, 31), id="dot-one-digit-month"),
        pytest.param("2027-1-31", date(2027, 1, 31), id="dash-one-digit-month"),
        pytest.param("2027/1/31", date(2027, 1, 31), id="slash-one-digit-month"),
        pytest.param("2027-3-5", date(2027, 3, 5), id="one-digit-month-and-day"),
        pytest.param("2027-01-5", date(2027, 1, 5), id="two-digit-month-one-digit-day"),
        pytest.param("2027-1-05", date(2027, 1, 5), id="one-digit-month-two-digit-day"),
    ],
)
def test_year_first_month_and_day_take_one_or_two_digits(word: str, expected: date) -> None:
    assert one(word) == FixedDate(expected)


@pytest.mark.parametrize(
    "word",
    [
        pytest.param("2027-2-30", id="feb-30"),
        pytest.param("2027-13-1", id="month-13"),
        pytest.param("2027-0-5", id="month-0"),
        pytest.param("2027-1-0", id="day-0"),
    ],
)
def test_one_digit_year_first_dates_that_do_not_exist_are_a_value_error(word: str) -> None:
    with pytest.raises(ValueError, match=r"day|month"):
        parse_date_part([word], TODAY)


@pytest.mark.parametrize(
    "word", ["2026-13-45", "2026-02-30", "2026-00-10", "2026/11/31", "2027.02.30"]
)
def test_year_first_dates_that_do_not_exist_are_a_value_error(word: str) -> None:
    with pytest.raises(ValueError, match=r"day|month"):
        parse_date_part([word], TODAY)


# --- numeric dates that do not start with a four-digit year ----------------


@pytest.mark.parametrize(
    "word",
    [
        "3/4",
        "03.04.2026",
        "11-25",
        "5-3",
        "31.12",
        "1/2/26",
        "25/11/2026",
        "31.01.2027",
        "27.01.31",
    ],
)
def test_numeric_dates_without_a_four_digit_year_first_are_refused(word: str) -> None:
    with pytest.raises(AmbiguousDueError) as caught:
        parse_date_part([word], TODAY)
    assert str(caught.value) == (
        f"'{word}' is refused: a numeric date must start with a four-digit year. "
        "Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31."
    )


@pytest.mark.parametrize(
    ("today", "example"),
    [
        pytest.param(date(2027, 1, 30), "2027-01-31", id="day-before-31-january"),
        pytest.param(date(2027, 1, 31), "2028-01-31", id="on-31-january"),
        pytest.param(date(2026, 11, 24), "2027-01-31", id="late-in-the-year"),
    ],
)
def test_refusal_example_is_the_next_31_january(today: date, example: str) -> None:
    with pytest.raises(AmbiguousDueError) as caught:
        parse_date_part(["3/4"], today)
    assert f"for example {example} or jan 31." in str(caught.value)


def test_the_numeric_date_refusal_is_a_due_time_error() -> None:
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
