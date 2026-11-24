"""Tests of normalize: cleaning the text before it is read."""

import pytest

from tq.domain.due.normalize import normalize


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("tomorrow 9am", "tomorrow 9am"),
        ("  tomorrow   9am  ", "tomorrow 9am"),
        ("TOMORROW 9AM", "tomorrow 9am"),
        ("Fri 5PM", "fri 5pm"),
        ("tomorrow\t9am\n", "tomorrow 9am"),
        ("fri@5pm", "fri 5pm"),
        ("fri @ 5pm", "fri 5pm"),
        ("tomorrow at 9am", "tomorrow 9am"),
        ("AT noon", "noon"),
        ("2027-03-05T14:00", "2027-03-05 14:00"),
        ("2027/03/05t9:30", "2027/03/05 9:30"),
        ("+1h30m", "+1h30m"),
        ("in 2 hours", "in 2 hours"),
        ("", ""),
        ("   ", ""),
    ],
)
def test_normalize(typed: str, expected: str) -> None:
    assert normalize(typed) == expected


def test_the_word_at_is_removed_only_as_a_whole_word() -> None:
    assert normalize("saturday") == "saturday"
    assert normalize("sat at 5pm") == "sat 5pm"


def test_a_t_inside_a_word_is_not_a_date_time_separator() -> None:
    assert normalize("tomorrow") == "tomorrow"
    assert normalize("oct 5") == "oct 5"
