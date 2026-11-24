"""Tests of times of day: 17:30, 9:30, 9am, 5:30pm, noon, midnight."""

from datetime import time

import pytest

from tq.domain.due.times import parse_time_part


@pytest.mark.parametrize(
    ("token", "expected"),
    [
        ("17:30", time(17, 30)),
        ("09:00", time(9, 0)),
        ("9:30", time(9, 30)),
        ("0:00", time(0, 0)),
        ("00:00", time(0, 0)),
        ("23:59", time(23, 59)),
        ("9am", time(9, 0)),
        ("9pm", time(21, 0)),
        ("11am", time(11, 0)),
        ("5:30pm", time(17, 30)),
        ("5:30am", time(5, 30)),
        ("12am", time(0, 0)),
        ("12pm", time(12, 0)),
        ("12:30am", time(0, 30)),
        ("12:30pm", time(12, 30)),
        ("1am", time(1, 0)),
        ("noon", time(12, 0)),
        ("midnight", time(0, 0)),
    ],
)
def test_accepted_forms(token: str, expected: time) -> None:
    assert parse_time_part([token]) == (expected, [])


def test_only_the_first_word_is_used_and_the_rest_is_handed_back() -> None:
    assert parse_time_part(["9am", "foo", "bar"]) == (time(9, 0), ["foo", "bar"])


@pytest.mark.parametrize(
    "words",
    [
        [],
        ["foo"],
        ["9"],
        ["9:5"],
        ["noonish"],
        ["am"],
        ["9 am"],
        ["+2h"],
        ["2026-11-25"],
    ],
)
def test_words_that_are_not_a_time_are_left_alone(words: list[str]) -> None:
    assert parse_time_part(words) == (None, words)


@pytest.mark.parametrize(
    "token", ["25:00", "24:00", "12:60", "99:99", "13pm", "0am", "0pm", "13:00pm", "9:99am", "00pm"]
)
def test_digits_that_are_not_a_real_time_are_a_value_error(token: str) -> None:
    with pytest.raises(ValueError, match=r"hour|minute"):
        parse_time_part([token])
