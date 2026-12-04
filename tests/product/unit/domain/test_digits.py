"""Tests of ``digits``: whole numbers of any length to and from decimal digits (D-10).

The pieces are 1000 digits long, so the cases sit on both sides of each edge: no piece, one
full piece, a piece and a carry, and inputs far longer than Python's own 4300-digit limit.
"""

import pytest

from tq.domain.digits import digits_of, int_from_digits

PIECE = 1000
BEYOND_PYTHONS_LIMIT = 2500


@pytest.mark.parametrize(
    ("digits", "number"),
    [
        ("0", 0),
        ("000", 0),
        ("7", 7),
        ("007", 7),
        ("1" + "0" * (PIECE - 1), 10 ** (PIECE - 1)),
        ("9" * PIECE, 10**PIECE - 1),
        ("1" + "0" * PIECE, 10**PIECE),
        ("1" + "0" * (PIECE - 1) + "1", 10**PIECE + 1),
        ("1" + "0" * (2 * PIECE), 10 ** (2 * PIECE)),
        ("1" + "0" * BEYOND_PYTHONS_LIMIT, 10**BEYOND_PYTHONS_LIMIT),
        ("0" * PIECE + "5", 5),
        ("0" * (2 * PIECE) + "1" + "0" * PIECE, 10**PIECE),
    ],
)
def test_digits_are_read_as_the_number_they_spell(digits: str, number: int) -> None:
    assert int_from_digits(digits) == number


@pytest.mark.parametrize(
    ("number", "digits"),
    [
        (0, "0"),
        (7, "7"),
        (10 ** (PIECE - 1), "1" + "0" * (PIECE - 1)),
        (10**PIECE - 1, "9" * PIECE),
        (10**PIECE, "1" + "0" * PIECE),
        (10**PIECE + 1, "1" + "0" * (PIECE - 1) + "1"),
        (
            10 ** (2 * PIECE) + 10**PIECE + 1,
            "1" + "0" * (PIECE - 1) + "1" + "0" * (PIECE - 1) + "1",
        ),
        (10**BEYOND_PYTHONS_LIMIT, "1" + "0" * BEYOND_PYTHONS_LIMIT),
    ],
)
def test_a_number_is_written_in_digits_with_zeros_kept_inside_it(number: int, digits: str) -> None:
    assert digits_of(number) == digits


def test_a_piece_that_is_mostly_zeros_keeps_its_zeros() -> None:
    """The inner pieces are padded to a full 1000 digits: 1 followed by a piece of 0...01."""
    written = digits_of(10**PIECE + 1)
    assert len(written) == PIECE + 1
    assert written.startswith("1")
    assert written.endswith("0" * (PIECE - 1) + "1")


@pytest.mark.parametrize(
    "digits",
    [
        "0",
        "000",
        "1",
        "9" * (PIECE - 1),
        "9" * PIECE,
        "9" * (PIECE + 1),
        "1" + "0" * BEYOND_PYTHONS_LIMIT,
        "1" + "0" * BEYOND_PYTHONS_LIMIT + "1",
        "1234567890" * 440,
    ],
)
def test_digits_survive_a_round_trip_without_their_leading_zeros(digits: str) -> None:
    assert digits_of(int_from_digits(digits)) == (digits.lstrip("0") or "0")


@pytest.mark.parametrize("zeros", [0, 1, 999, 1000, 1001, 2999, 3000])
def test_a_one_followed_by_zeros_round_trips_exactly(zeros: int) -> None:
    text = "1" + "0" * zeros
    assert digits_of(int_from_digits(text)) == text


@pytest.mark.parametrize("zeros", [0, 1, 999, 1000, 1001, 2999, 3000])
def test_a_one_between_zeros_round_trips_exactly(zeros: int) -> None:
    text = "1" + "0" * zeros + "1"
    assert digits_of(int_from_digits(text)) == text
