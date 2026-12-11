"""Tests of normalize: cleaning the text before it is read."""

import pytest

from tq.domain.due.normalize import normalize


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("tomorrow 9am", "tomorrow 9am"),
        ("  tomorrow   9am  ", "tomorrow 9am"),
        ("TOMORROW 9AM", "tomorrow 9am"),
        ("tomorrow\t9am\n", "tomorrow 9am"),
        ("fri@5pm", "fri 5pm"),
        ("tomorrow at 9am", "tomorrow 9am"),
        ("AT noon", "noon"),
        ("2027-03-05T14:00", "2027-03-05 14:00"),
        ("2027/03/05t9:30", "2027/03/05 9:30"),
        ("2027.03.05T14:00", "2027.03.05 14:00"),
        ("2027.03.05t9:30", "2027.03.05 9:30"),
        ("2027-3-5T9:30", "2027-3-5 9:30"),
        ("2027/1/31t09:00", "2027/1/31 09:00"),
        ("2027.1.31T9:30", "2027.1.31 9:30"),
        ("2027-01-5T14:00", "2027-01-5 14:00"),
        ("+1h30m", "+1h30m"),
        ("in 2 hours", "in 2 hours"),
        pytest.param("", "", id="empty"),
        pytest.param("   ", "", id="blank"),
    ],
)
def test_normalize(typed: str, expected: str) -> None:
    assert normalize(typed) == expected


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("5 pm", "5pm"),
        ("5 PM", "5pm"),
        ("12 am", "12am"),
        ("5:30 pm", "5:30pm"),
        ("tomorrow at 9 am", "tomorrow 9am"),
        ("  fri   5   pm  ", "fri 5pm"),
        ("2027-03-05 9 am", "2027-03-05 9am"),
    ],
)
def test_a_clock_word_and_a_separate_am_or_pm_become_one_word(typed: str, expected: str) -> None:
    assert normalize(typed) == expected


@pytest.mark.parametrize(
    "typed",
    ["in 5 days", "5 pmx", "5 amazing", "100 pm", "pm", "pm 5", "noon pm", "5:3 pm", "5.30 pm"],
)
def test_only_a_clock_word_followed_by_the_whole_word_am_or_pm_is_joined(typed: str) -> None:
    assert normalize(typed) == typed


def test_the_word_at_is_removed_only_as_a_whole_word() -> None:
    assert normalize("saturday") == "saturday"
    assert normalize("sat at 5pm") == "sat 5pm"


def test_a_t_inside_a_word_is_not_a_date_time_separator() -> None:
    assert normalize("tomorrow") == "tomorrow"
    assert normalize("oct 5") == "oct 5"
