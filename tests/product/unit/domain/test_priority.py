"""Tests of the priority values and of parsing what the user typed."""

import pytest

from tq.domain.errors import InvalidPriorityError, TqError
from tq.domain.priority import DEFAULT_PRIORITY, Priority, parse_priority

ACCEPTED = [
    ("high", Priority.HIGH),
    ("medium", Priority.MEDIUM),
    ("low", Priority.LOW),
    ("h", Priority.HIGH),
    ("m", Priority.MEDIUM),
    ("l", Priority.LOW),
    ("1", Priority.HIGH),
    ("2", Priority.MEDIUM),
    ("3", Priority.LOW),
]


@pytest.mark.parametrize(("text", "expected"), ACCEPTED)
@pytest.mark.parametrize("change_case", [str.lower, str.upper, str.title])
def test_every_accepted_spelling_in_any_case(text: str, expected: Priority, change_case) -> None:
    assert parse_priority(change_case(text)) is expected


@pytest.mark.parametrize(("text", "expected"), ACCEPTED)
def test_surrounding_whitespace_is_ignored(text: str, expected: Priority) -> None:
    assert parse_priority(f"  {text}\t") is expected


@pytest.mark.parametrize(
    "text",
    ["urgent", "4", "0", "-1", "", "   ", "hi", "highest", "1.0", "none", "٢", "h m"],
)
def test_anything_else_is_rejected(text: str) -> None:
    with pytest.raises(InvalidPriorityError):
        parse_priority(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [("01", Priority.HIGH), ("003", Priority.LOW), (" 02 ", Priority.MEDIUM)],
)
def test_leading_zeros_count_in_a_number(text: str, expected: Priority) -> None:
    assert parse_priority(text) is expected


@pytest.mark.parametrize("text", ["0", "00"])
def test_zero_with_any_number_of_zeros_is_refused_quoting_the_text(text: str) -> None:
    with pytest.raises(InvalidPriorityError) as caught:
        parse_priority(text)
    assert f"'{text}'" in str(caught.value)


def test_the_error_names_the_bad_value_and_lists_every_accepted_one() -> None:
    with pytest.raises(InvalidPriorityError) as caught:
        parse_priority("urgent")
    message = str(caught.value)
    assert "urgent" in message
    for accepted in ("high", "medium", "low", "h", "m", "l", "1", "2", "3"):
        assert accepted in message


@pytest.mark.parametrize("text", ["urgent", "4", "don't"])
def test_the_message_quotes_the_value_as_typed_in_single_quotes(text: str) -> None:
    with pytest.raises(InvalidPriorityError) as caught:
        parse_priority(text)
    assert str(caught.value) == (
        f"Unknown priority '{text}'. Use high, medium or low (or h, m, l, or 1, 2, 3)."
    )


def test_the_error_is_a_tq_error() -> None:
    assert issubclass(InvalidPriorityError, TqError)


def test_numbers_put_the_most_urgent_first() -> None:
    assert [int(p) for p in (Priority.HIGH, Priority.MEDIUM, Priority.LOW)] == [1, 2, 3]
    assert sorted([Priority.LOW, Priority.HIGH, Priority.MEDIUM]) == [
        Priority.HIGH,
        Priority.MEDIUM,
        Priority.LOW,
    ]


def test_each_priority_has_a_lowercase_label() -> None:
    assert [p.label for p in Priority] == ["high", "medium", "low"]


def test_the_default_is_medium() -> None:
    assert DEFAULT_PRIORITY is Priority.MEDIUM
