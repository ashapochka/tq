"""Tests of CommandParser: a usage error that repeats typed words safely (program-help)."""

import pytest

from tq.cli.command_parser import CommandParser


def make_parser() -> CommandParser:
    parser = CommandParser(prog="tq list")
    parser.add_argument("--done", action="store_true")
    return parser


def usage_error(parser: CommandParser, argv: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    with pytest.raises(SystemExit) as stopped:
        parser.parse_args(argv)
    assert stopped.value.code == 2
    return capsys.readouterr().err


def test_a_control_character_in_the_message_is_written_as_an_escape(
    capsys: pytest.CaptureFixture[str],
) -> None:
    error = usage_error(make_parser(), ["x\x1b[2J"], capsys)
    assert error.splitlines()[-1] == "tq list: error: unrecognized arguments: x\\x1b[2J"


def test_a_line_end_in_the_message_is_written_as_an_escape(
    capsys: pytest.CaptureFixture[str],
) -> None:
    error = usage_error(make_parser(), ["a\nb"], capsys)
    assert error.splitlines()[-1] == "tq list: error: unrecognized arguments: a\\nb"


def test_the_value_given_to_a_flag_is_quoted_with_single_quotes(
    capsys: pytest.CaptureFixture[str],
) -> None:
    error = usage_error(make_parser(), ["--done=don't"], capsys)
    expected = "tq list: error: argument --done: ignored explicit argument 'don't'"
    assert error.splitlines()[-1] == expected


def test_the_value_given_to_a_flag_has_its_control_characters_escaped(
    capsys: pytest.CaptureFixture[str],
) -> None:
    error = usage_error(make_parser(), ["--done=a\x1bb"], capsys)
    expected = "tq list: error: argument --done: ignored explicit argument 'a\\x1bb'"
    assert error.splitlines()[-1] == expected


def test_the_error_hint_follows_the_error_line_as_it_is(
    capsys: pytest.CaptureFixture[str],
) -> None:
    parser = make_parser()
    parser.error_hint = "tq: try\tthis\ntq: and that"
    lines = usage_error(parser, ["x"], capsys).split("\n")
    assert lines[-4:] == [
        "tq list: error: unrecognized arguments: x",
        "tq: try\tthis",
        "tq: and that",
        "",
    ]


def test_there_is_no_hint_by_default(capsys: pytest.CaptureFixture[str]) -> None:
    parser = make_parser()
    assert parser.error_hint is None
    error = usage_error(parser, ["x"], capsys)
    assert error.splitlines()[-1] == "tq list: error: unrecognized arguments: x"
