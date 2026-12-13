"""Tests of the plain-word rule behind the title advice of ``add``."""

import pytest

from tq.domain.due.plain_words import TIME_LETTER_WORDS, has_plain_word


@pytest.mark.parametrize(
    "words",
    [
        pytest.param(["call", "dentist"], id="title words"),
        pytest.param(["3", "copies"], id="word after a number"),
        pytest.param(["купить", "молоко"], id="another alphabet"),
        pytest.param(["9:5", "call"], id="plain word after a broken time"),
        pytest.param(["next", "week"], id="date words tq does not accept"),
        pytest.param(["amount"], id="starts like am"),
        pytest.param(["approx."], id="dotted plain word"),
    ],
)
def test_a_word_with_a_letter_and_no_digit_is_a_plain_word(words: list[str]) -> None:
    assert has_plain_word(words)


@pytest.mark.parametrize(
    "words",
    [
        pytest.param([], id="empty"),
        pytest.param(["9:5"], id="broken time"),
        pytest.param(["9:5", "PM"], id="broken time and a separate PM"),
        pytest.param(["9.05"], id="dotted time"),
        pytest.param(["9:5pm"], id="letters stuck to digits"),
        pytest.param(["T9:5Z"], id="iso time"),
        pytest.param(["+01:00"], id="offset"),
        pytest.param(["2027"], id="year"),
        pytest.param(["-", "..."], id="punctuation only"),
        pytest.param(["a.m."], id="dotted a.m."),
        pytest.param(["P.M."], id="dotted capital P.M."),
        pytest.param(["p.m."], id="dotted p.m."),
        pytest.param(["u.t.c."], id="dotted u.t.c."),
    ],
)
def test_digits_marks_and_time_letters_alone_are_no_plain_word(words: list[str]) -> None:
    assert not has_plain_word(words)


def test_the_time_letter_words_are_exactly_the_specified_ones() -> None:
    assert frozenset({"am", "pm", "a", "p", "z", "utc"}) == TIME_LETTER_WORDS


@pytest.mark.parametrize("word", ["AM", "Pm", "A", "P", "Z", "UTC", "Utc", "utc"])
def test_a_time_letter_word_is_no_plain_word_in_any_letter_case(word: str) -> None:
    assert not has_plain_word([word])
