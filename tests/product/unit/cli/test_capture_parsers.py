"""Tests of how ``add``'s words are read: lookalike options and a missing priority value."""

import pytest

from tq.cli.capture_parsers import read_add_arguments

TITLE_HINT = "tq add: if '{word}' is part of the title, write -- before the title words."
PRIORITY_HINT = "tq add: for a priority, write -p high (with a space)."


def refused(argv: list[str], capsys: pytest.CaptureFixture[str]) -> list[str]:
    with pytest.raises(SystemExit) as caught:
        read_add_arguments(argv, "tq")
    assert caught.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    return captured.err.splitlines()


def test_a_priority_lookalike_gets_the_title_hint_then_the_priority_hint(capsys) -> None:
    lines = refused(["buy", "-phigh"], capsys)
    assert "tq add: error: unrecognized arguments: -phigh" in lines
    at = lines.index(TITLE_HINT.format(word="-phigh"))
    assert lines[at + 1] == PRIORITY_HINT


def test_another_lookalike_gets_the_title_hint_only(capsys) -> None:
    lines = refused(["buy", "-hot"], capsys)
    assert "tq add: error: unrecognized arguments: -hot" in lines
    assert TITLE_HINT.format(word="-hot") in lines
    assert PRIORITY_HINT not in lines


@pytest.mark.parametrize("argv", [["buy", "-p"], ["buy", "--priority"]])
def test_a_priority_option_as_the_last_word_is_missing_its_value(argv, capsys) -> None:
    lines = refused(argv, capsys)
    assert any("argument -p/--priority: expected one argument" in line for line in lines)
    assert PRIORITY_HINT in lines


@pytest.mark.parametrize("argv", [["buy", "-p", "-hot"], ["buy", "--priority", "-hot"]])
def test_a_priority_option_followed_by_an_option_lookalike_is_missing_its_value(
    argv, capsys
) -> None:
    lines = refused(argv, capsys)
    assert any("argument -p/--priority: expected one argument" in line for line in lines)
    assert PRIORITY_HINT in lines
    assert not any("unrecognized arguments" in line for line in lines)


@pytest.mark.parametrize("argv", [["call", "-p", "--help"], ["-p", "-h"]])
def test_help_after_the_priority_option_prints_add_help_and_exits_zero(
    argv, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as caught:
        read_add_arguments(argv, "tq")
    assert caught.value.code == 0
    captured = capsys.readouterr()
    assert captured.out.startswith("usage: tq add")
    assert captured.err == ""


def test_a_dash_and_a_digit_after_the_priority_option_is_its_value() -> None:
    args = read_add_arguments(["buy", "-p", "-5"], "tq")
    assert args.priority == "-5"
    assert args.title == ["buy"]
