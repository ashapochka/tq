"""Tests of the hint and warning texts that ``render`` builds for group 3 and 4."""

import pytest

from tq.render import format_dash_title_hint, format_unknown_time_zone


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
