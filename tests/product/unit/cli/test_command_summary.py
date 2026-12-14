"""Tests of the command's summary kept in the trace line (design D5)."""

import pytest

from tq.cli.command_summary import summarize_command
from tq.domain.command_summary import CommandSummary

COMMANDS = ("add", "list", "when", "dup", "done", "undo", "rm", "restore", "purge", "watch")
EMPTY = CommandSummary(command="", options=(), ids=(), words=0)


def summary_of(*argv: str) -> CommandSummary:
    """Summarize the words of one command line."""
    return summarize_command(list(argv), COMMANDS)


def test_an_add_keeps_its_option_names_and_counts_every_other_word() -> None:
    result = summary_of("add", "call", "the", "dentist", "--due", "fri", "-p", "1")
    assert result == CommandSummary("add", ("--due", "-p"), (), 5)


def test_the_task_ids_of_a_command_come_in_both_forms() -> None:
    assert summary_of("done", "3", "#4") == CommandSummary("done", (), (3, 4), 0)


def test_only_the_ids_that_come_first_after_the_command_are_ids() -> None:
    assert summary_of("done", "3", "buy", "4") == CommandSummary("done", (), (3,), 2)


def test_add_keeps_no_ids_because_a_title_may_start_with_a_number() -> None:
    assert summary_of("add", "3", "apples") == CommandSummary("add", (), (), 2)


def test_the_task_id_form_is_the_command_id() -> None:
    assert summary_of("3", "--due", "fri") == CommandSummary("id", ("--due",), (3,), 1)


def test_the_task_id_form_with_a_hash_is_the_command_id() -> None:
    assert summary_of("#3") == CommandSummary("id", (), (3,), 0)


def test_an_unknown_first_word_is_not_kept() -> None:
    assert summary_of("buy", "milk") == CommandSummary("unknown", (), (), 1)


def test_no_arguments_give_an_empty_command() -> None:
    assert summary_of() == EMPTY


@pytest.mark.parametrize("word", ["-h", "--help", "--version"])
def test_help_and_version_are_named_as_the_command(word: str) -> None:
    assert summary_of(word).command == word


def test_an_option_is_cut_at_the_equals_sign_and_repeats_are_kept() -> None:
    result = summary_of("add", "x", "--due=fri", "-p", "-p")
    assert result.options == ("--due", "-p", "-p")
    assert result.words == 1


def test_a_lone_dash_is_a_word_and_not_an_option() -> None:
    assert summary_of("add", "-") == CommandSummary("add", (), (), 1)


def test_a_dash_digit_value_is_a_word_and_not_an_option() -> None:
    """Rules out: a value such as -50 kept as an option name (it may be private text)."""
    assert summary_of("add", "pay", "-50", "dollars") == CommandSummary("add", (), (), 3)


def test_a_dash_digit_due_value_after_the_task_id_is_a_word() -> None:
    """Rules out: -1h kept as an option name."""
    assert summary_of("3", "--due", "-1h") == CommandSummary("id", ("--due",), (3,), 1)


def test_a_single_dash_word_longer_than_one_letter_is_a_word() -> None:
    """Rules out: -pizza kept as an option name."""
    assert summary_of("add", "-pizza") == CommandSummary("add", (), (), 1)


def test_a_long_option_with_a_value_keeps_only_its_name() -> None:
    """Guard: the cut at ``=`` survives the option-name rule."""
    assert summary_of("list", "--done=x").options == ("--done",)


def test_a_single_letter_option_is_kept() -> None:
    """Guard: a short option is still an option name."""
    assert summary_of("list", "-p").options == ("-p",)


def test_when_takes_no_task_ids() -> None:
    """Rules out: the 9 of ``when 9 dec`` kept as a task ID."""
    assert summary_of("when", "9", "dec") == CommandSummary("when", (), (), 2)


def test_the_double_dash_word_counts_in_neither_options_nor_ids_nor_words() -> None:
    assert summary_of("done", "--", "-x", "5") == CommandSummary("done", (), (), 2)
