"""Tests of ``ask``: a question on standard error, one line of answer read (design D3)."""

import io

import pytest

from tq.cli.prompts import ask


def test_the_question_goes_on_standard_error_with_no_line_end(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ask("Title: ", io.StringIO("milk\n"))
    captured = capsys.readouterr()
    assert captured.err == "Title: "
    assert captured.out == ""


def test_an_answer_with_a_line_end_is_returned_as_read_and_adds_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert ask("Title: ", io.StringIO("milk\nmore\n")) == "milk\n"
    assert capsys.readouterr().err == "Title: "


def test_the_end_of_input_returns_empty_and_ends_the_line_on_standard_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert ask("Title: ", io.StringIO("")) == ""
    assert capsys.readouterr().err == "Title: \n"


def test_an_answer_without_a_line_end_is_returned_and_the_line_is_ended(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert ask("Title: ", io.StringIO("milk")) == "milk"
    assert capsys.readouterr().err == "Title: \n"
