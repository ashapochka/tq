"""Tests of ``calendar_errors``: one error class per kind of sign-in refusal, and its hint."""

from typing import get_args

import pytest

from tq.domain import calendar_errors
from tq.domain.calendar_errors import (
    SHORT_CODE,
    CalendarError,
    CalendarHint,
    ClientFileError,
    NoClientError,
    SignInRefusedError,
    SignInTimeoutError,
)
from tq.domain.errors import TqError

KINDS = [ClientFileError, NoClientError, SignInRefusedError, SignInTimeoutError]

HINTS = {
    "give_client_file",
    "again",
    "again_allow",
    "again_paste",
    "again_later",
    "check_connection",
    "enable_api",
    "set_up_again",
    "try_later",
}


def test_the_hints_are_exactly_the_nine_of_the_design() -> None:
    assert set(get_args(CalendarHint)) == HINTS
    assert len(get_args(CalendarHint)) == 9


@pytest.mark.parametrize("kind", KINDS, ids=lambda kind: kind.__name__)
def test_each_error_is_a_calendar_error_that_shows_its_whole_message(
    kind: type[CalendarError],
) -> None:
    error = kind("a complete sentence.")
    assert isinstance(error, CalendarError)
    assert isinstance(error, TqError)
    assert str(error) == "a complete sentence."
    assert str(error) == "a complete sentence."


@pytest.mark.parametrize("kind", KINDS, ids=lambda kind: kind.__name__)
def test_a_kind_has_no_hint_unless_given_one(kind: type[CalendarError]) -> None:
    assert kind("a complete sentence.").hint is None


def test_a_calendar_error_keeps_its_message_and_its_hint() -> None:
    error = CalendarError("the cause.", "again")
    assert (str(error), error.hint) == ("the cause.", "again")


def test_a_calendar_error_has_no_message_attribute() -> None:
    """Rules out a second copy of the text beside ``str(error)`` (design, F-03)."""
    assert not hasattr(CalendarError("the cause."), "message")


def test_a_calendar_error_without_a_hint_has_none() -> None:
    assert CalendarError("the cause.").hint is None


@pytest.mark.parametrize("kind", KINDS, ids=lambda kind: kind.__name__)
def test_no_kind_of_refusal_is_a_kind_of_another(kind: type[CalendarError]) -> None:
    others = [other for other in KINDS if other is not kind]
    assert not any(issubclass(kind, other) for other in others)


def test_there_is_no_class_for_the_whole_line_any_more() -> None:
    """C1: the command line re-raises the error's own class; rules out a wrapper class."""
    assert not hasattr(calendar_errors, "CalendarRefusedError")


def test_add_hint_appends_the_sentence_to_the_message() -> None:
    """C1: rules out a hint sentence missing from ``str(error)``."""
    error = SignInTimeoutError("the cause.", "again")
    error.add_hint("Do this.")
    assert str(error) == "the cause. Do this."
    assert error.args[0] == "the cause. Do this."


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("invalid_grant", id="a snake-case code"),
        pytest.param("accessNotConfigured", id="a camel-case reason"),
        pytest.param("a" * 40, id="forty letters"),
    ],
)
def test_short_code_matches_googles_short_codes(text: str) -> None:
    """C6: rules out a pattern that refuses capitals (accessNotConfigured)."""
    assert SHORT_CODE.fullmatch(text)


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("a" * 41, id="forty-one letters"),
        pytest.param("has space", id="a space"),
        pytest.param("", id="an empty text"),
    ],
)
def test_short_code_refuses_other_text(text: str) -> None:
    """C6: rules out a pattern that takes free text or a long description."""
    assert not SHORT_CODE.fullmatch(text)
