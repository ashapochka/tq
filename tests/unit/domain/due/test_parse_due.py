"""Tests of parse_due as a whole: the forms, how they combine, and robustness."""

import random
from datetime import datetime, timedelta, timezone

import pytest

from tq.domain.due import ACCEPTED_FORMS_HELP, longest_valid_prefix, parse_due
from tq.domain.errors import AmbiguousDueError, DueTimeError, UnrecognizedDueError

TUESDAY_8AM = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)


def utc(*args: int) -> datetime:
    return datetime(*args, tzinfo=timezone.utc)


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
def test_ambiguous_numeric_dates_are_refused_with_a_suggestion(text: str) -> None:
    with pytest.raises(AmbiguousDueError, match="month name"):
        parse_due(text, TUESDAY_8AM)


@pytest.mark.parametrize(
    "text",
    ["9", "tomorrow at 9", "blah blah", "tomorrow 9am foo", "fri fri", "9am 10am", "next friday"],
)
def test_text_that_is_not_fully_understood_lists_the_accepted_forms(text: str) -> None:
    with pytest.raises(UnrecognizedDueError) as caught:
        parse_due(text, TUESDAY_8AM)
    assert ACCEPTED_FORMS_HELP in str(caught.value)


@pytest.mark.parametrize("text", ["13pm", "2026-13-45 25:99", "feb 30", "dec 32", "2026-02-30"])
def test_dates_and_times_that_do_not_exist_are_refused(text: str) -> None:
    with pytest.raises(DueTimeError, match="not a real"):
        parse_due(text, TUESDAY_8AM)


def test_today_without_a_time_after_nine_asks_for_a_time() -> None:
    with pytest.raises(DueTimeError, match="Give a time"):
        parse_due("today", utc(2026, 11, 24, 10, 0))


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
        (["tomorrow", "9am", "call", "dentist"], 2),
        (["fri", "call"], 1),
        (["tomorrow", "9am"], 1),  # "tomorrow" alone is valid; only proper prefixes count
        (["tomorrow"], 0),  # a single word has no proper prefix
        (["blah", "blah"], 0),
        (["tomorrow", "foo", "bar"], 1),
        ([], 0),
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
