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


ESCAPE_WORD = "a\x1b[2Jb"
ESCAPE_SHOWN = "'a\\x1b[2Jb'"


def test_the_dash_title_hint_writes_a_control_character_as_an_escape() -> None:
    assert format_dash_title_hint("tq", ESCAPE_WORD) == (
        f"tq add: if {ESCAPE_SHOWN} is part of the title, write -- before the title words."
    )


def test_the_time_zone_warning_writes_a_control_character_as_an_escape() -> None:
    assert format_unknown_time_zone("tq", ESCAPE_WORD) == (
        f"tq: warning: TZ is {ESCAPE_SHOWN}, which is not a known time zone; "
        "times are read and shown in UTC."
    )


def test_the_after_version_message_writes_a_control_character_as_an_escape() -> None:
    assert format_after_version("tq", ESCAPE_WORD) == (
        f"tq: unexpected {ESCAPE_SHOWN} after --version. Try 'tq --version'."
    )


def test_the_unknown_command_message_writes_a_control_character_as_an_escape() -> None:
    assert format_unknown_command("tq", ESCAPE_WORD) == (
        f"tq: unknown command {ESCAPE_SHOWN}. Try 'tq --help'."
    )


def test_the_when_hint_gives_an_example_command() -> None:
    assert format_when_hint("tq") == (
        "tq when: give only the words of a due time, for example: tq when tomorrow 9am."
    )


def test_the_when_hint_uses_the_program_it_is_given() -> None:
    assert format_when_hint("tqx") == (
        "tqx when: give only the words of a due time, for example: tqx when tomorrow 9am."
    )


def test_the_done_refusal_names_the_command_that_puts_a_task_back() -> None:
    from tq.render.hints import format_task_done

    assert (
        format_task_done("tq", [2])
        == "Task #2 is done; put it back on the list first with: tq undo 2"
    )


def test_the_done_refusal_gives_one_hint_for_several_tasks_in_the_order_given() -> None:
    from tq.render.hints import format_task_done

    assert format_task_done("tqx", [3, 1, 2]) == (
        "Tasks #3, #1 and #2 are done; put them back on the list first with: tqx undo 3 1 2"
    )
    assert format_task_done("tq", [3, 1]) == (
        "Tasks #3 and #1 are done; put them back on the list first with: tq undo 3 1"
    )


def test_the_due_example_puts_a_time_after_the_due_words() -> None:
    from tq.render.hints import format_due_example

    assert format_due_example("tq", ["1"], ["today"]) == "tq 1 --due today 17:00"
    assert format_due_example("tq", ["dup", "1"], ["today"]) == "tq dup 1 --due today 17:00"
    assert format_due_example("tqx", ["2", "1"], ["next", "fri"]) == (
        "tqx 2 1 --due next fri 17:00"
    )


def test_the_due_example_quotes_a_word_the_shell_would_read_as_a_comment() -> None:
    from tq.render.hints import format_due_example

    assert format_due_example("tq", ["#1"], ["today"]) == "tq '#1' --due today 17:00"


def test_the_command_first_hint_writes_the_command_before_one_id() -> None:
    from tq.render.hints import format_command_first_hint

    assert (
        format_command_first_hint("tq", "done", ["3"])
        == "tq: to run done on these tasks, write: tq done 3"
    )


def test_the_command_first_hint_quotes_a_word_for_the_shell_and_keeps_the_order() -> None:
    from tq.render.hints import format_command_first_hint

    assert (
        format_command_first_hint("tq", "rm", ["1", "#2", "3"])
        == "tq: to run rm on these tasks, write: tq rm 1 '#2' 3"
    )


def test_the_command_first_hint_keeps_words_after_the_command() -> None:
    from tq.render.hints import format_command_first_hint

    assert (
        format_command_first_hint("tq", "dup", ["4", "--due", "fri"])
        == "tq: to run dup on these tasks, write: tq dup 4 --due fri"
    )


def test_the_command_first_hint_quotes_an_apostrophe_the_posix_way() -> None:
    from tq.render.hints import format_command_first_hint

    assert (
        format_command_first_hint("tq", "rm", ["1", "don't"])
        == "tq: to run rm on these tasks, write: tq rm 1 'don'\"'\"'t'"
    )


def test_the_command_first_hint_writes_a_control_character_as_an_escape() -> None:
    from tq.render.hints import format_command_first_hint

    text = format_command_first_hint("tq", "rm", ["1", "a\x1b[2J"])
    assert text.isprintable()
    assert text.endswith("\\x1b[2J'")


def test_the_command_first_hint_uses_the_program_it_is_given() -> None:
    from tq.render.hints import format_command_first_hint

    assert format_command_first_hint("x", "undo", ["2"]).endswith("write: x undo 2")
