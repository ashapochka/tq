"""Tests of ``validate_title`` and control characters: each one becomes a space (F-09, F-10)."""

import pytest

from tq.domain.errors import InvalidTitleError
from tq.domain.task import validate_title

# The first and last character of both ranges, a few in between, and the common ones.
CONTROL_CHARACTERS = [
    "\x00",
    "\x01",
    "\t",
    "\n",
    "\r",
    "\x0b",
    "\x0c",
    "\x1b",
    "\x1c",
    "\x1f",
    "\x7f",
    "\x80",
    "\x85",
    "\x9f",
]


@pytest.mark.parametrize("character", CONTROL_CHARACTERS)
def test_a_control_character_inside_a_title_becomes_one_space(character: str) -> None:
    assert validate_title(f"a{character}b") == "a b"


def test_each_control_character_becomes_its_own_space() -> None:
    assert validate_title("a\t\tb") == "a  b"
    assert validate_title("a\r\nb") == "a  b"


@pytest.mark.parametrize("character", CONTROL_CHARACTERS)
def test_a_control_character_at_either_end_is_trimmed_away(character: str) -> None:
    assert validate_title(f"{character}buy milk{character}") == "buy milk"


@pytest.mark.parametrize("raw", ["\x01\x02", "\t\n", " \x00 ", "\x9f"])
def test_a_title_of_control_characters_only_is_refused_as_empty(raw: str) -> None:
    with pytest.raises(InvalidTitleError, match=r"A title is required\."):
        validate_title(raw)


@pytest.mark.parametrize("character", ["\xa0", "\N{ZERO WIDTH SPACE}", "\xa1", "\xe9"])
def test_a_character_outside_the_two_control_ranges_is_kept(character: str) -> None:
    # U+00A0 is whitespace and U+200B is a format character, but neither is a control
    # character in the sense of the spec (U+0000-U+001F and U+007F-U+009F).
    assert validate_title(f"a{character}b") == f"a{character}b"


def test_a_title_without_control_characters_is_unchanged_but_trimmed() -> None:
    assert validate_title("  call mom & dad (urgent!) ") == "call mom & dad (urgent!)"
