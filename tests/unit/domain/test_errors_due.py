"""Tests of the due-time errors that carry data for hints (ADR-16 rules 1 and 2)."""

from datetime import time

import pytest

from tq.domain.errors import (
    DefaultTimePassedError,
    DueTimeError,
    DueTooFarError,
    PartlyRecognizedDueError,
    UnrecognizedDueError,
)


def test_the_default_time_passed_error_is_a_due_time_error() -> None:
    assert issubclass(DefaultTimePassedError, DueTimeError)


@pytest.mark.parametrize(
    ("default_time", "expected"),
    [
        (time(9, 0), "Today at 09:00 has already passed."),
        (time(7, 5), "Today at 07:05 has already passed."),
    ],
)
def test_the_default_time_passed_message_has_no_command_line_hint(
    default_time: time, expected: str
) -> None:
    error = DefaultTimePassedError(default_time)
    assert str(error) == expected
    assert error.default_time == default_time


def test_the_partly_recognized_error_is_an_unrecognized_due_error() -> None:
    assert issubclass(PartlyRecognizedDueError, UnrecognizedDueError)


def test_the_partly_recognized_error_keeps_its_message_and_the_understood_words() -> None:
    error = PartlyRecognizedDueError("Unrecognized due time 'x y'. Only 'x' reads.", "x")
    assert str(error) == "Unrecognized due time 'x y'. Only 'x' reads."
    assert error.understood == "x"


def test_the_too_far_error_is_a_due_time_error() -> None:
    assert issubclass(DueTooFarError, DueTimeError)
