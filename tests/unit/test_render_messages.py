"""Tests of the hint and warning texts that ``render`` builds for group 3 and 4."""

import pytest

from tq.render.hints import (
    format_after_version,
    format_dash_title_hint,
    format_unknown_command,
    format_unknown_time_zone,
    format_when_hint,
)


@pytest.mark.parametrize("word", ["-x", "-y", "-hello"])
def test_the_dash_title_hint_names_the_word_and_the_separator(word: str) -> None:
    assert format_dash_title_hint("tq", word) == (
        f"tq add: if '{word}' is part of the title, write -- before the title words."
    )


def test_the_dash_title_hint_uses_the_command_it_is_given() -> None:
    assert format_dash_title_hint("tqx", "-x") == (
        "tqx add: if '-x' is part of the title, write -- before the title words."
    )


@pytest.mark.parametrize("value", ["Nowhere/Land", "Mars", "Europe/Berlinn"])
def test_the_time_zone_warning_names_the_value_and_says_utc_is_used(value: str) -> None:
    assert format_unknown_time_zone("tq", value) == (
        f"tq: warning: TZ is '{value}', which is not a known time zone; "
        "times are read and shown in UTC."
    )


def test_the_time_zone_warning_uses_the_command_it_is_given() -> None:
    assert format_unknown_time_zone("tqx", "Mars") == (
        "tqx: warning: TZ is 'Mars', which is not a known time zone; "
        "times are read and shown in UTC."
    )


@pytest.mark.parametrize("word", ["x", "--help", "two words"])
def test_the_after_version_message_names_the_word(word: str) -> None:
    assert format_after_version("tq", word) == (
        f"tq: unexpected '{word}' after --version. Try 'tq --version'."
    )


def test_the_after_version_message_quotes_the_word_as_typed() -> None:
    assert format_after_version("tq", "C:\\x") == (
        "tq: unexpected 'C:\\x' after --version. Try 'tq --version'."
    )


def test_the_unknown_command_message_quotes_the_word_as_typed() -> None:
    assert format_unknown_command("tq", "don't") == (
        "tq: unknown command 'don't'. Try 'tq --help'."
    )


def test_the_after_version_message_uses_the_program_it_is_given() -> None:
    assert format_after_version("tqx", "x") == (
        "tqx: unexpected 'x' after --version. Try 'tqx --version'."
    )


@pytest.mark.parametrize("word", ["--versoin", "--vers", "-V"])
def test_an_unknown_word_with_a_dash_is_an_unknown_option(word: str) -> None:
    assert format_unknown_command("tq", word) == (f"tq: unknown option '{word}'. Try 'tq --help'.")


@pytest.mark.parametrize("word", ["lsit", "ad", "Add"])
def test_an_unknown_word_without_a_dash_is_an_unknown_command(word: str) -> None:
    assert format_unknown_command("tq", word) == (f"tq: unknown command '{word}'. Try 'tq --help'.")


def test_the_unknown_command_message_uses_the_program_it_is_given() -> None:
    assert format_unknown_command("tqx", "lsit") == (
        "tqx: unknown command 'lsit'. Try 'tqx --help'."
    )
    assert format_unknown_command("tqx", "-V") == "tqx: unknown option '-V'. Try 'tqx --help'."


def test_the_when_hint_gives_an_example_command() -> None:
    assert format_when_hint("tq") == (
        "tq when: give only the words of a due time, for example: tq when tomorrow 9am."
    )


def test_the_when_hint_uses_the_program_it_is_given() -> None:
    assert format_when_hint("tqx") == (
        "tqx when: give only the words of a due time, for example: tqx when tomorrow 9am."
    )
