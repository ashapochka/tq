"""Tests of words that start with a dash and a digit (D-05), through the real argument path.

The rule: such a word is never an option for ``add`` and ``when``, so ``--due -1h`` and
``when -1h`` reach the due parser and ``-5 degrees`` stays a title. These tests run
``cli.main`` and so pin whatever mechanism the parsers use: if a later Python changes how
argparse reads such words, they fail.
"""

import sqlite3

import pytest

from support.cli_runner import SETTINGS
from tq.storage.environment import Environment
from tq.storage.paths import database_path


def stored_titles() -> list[str]:
    path = database_path(Environment.of_this_process(), SETTINGS)
    if not path.exists():
        return []
    connection = sqlite3.connect(path)
    try:
        return [row[0] for row in connection.execute("SELECT title FROM tasks ORDER BY id")]
    finally:
        connection.close()


@pytest.mark.parametrize("word", ["-1h", "-5m", "-1", "-0d", "-2w"])
def test_a_due_value_starting_with_a_dash_and_a_digit_reaches_the_due_parser(
    word: str, run
) -> None:
    result = run("add", "call", "--due", word)
    assert result.code == 1
    assert result.err.startswith(f"tq: Unrecognized due time {word!r}. Use ")
    assert stored_titles() == []


@pytest.mark.parametrize("word", ["-1h", "-5m", "-0d"])
def test_when_reads_a_word_starting_with_a_dash_and_a_digit_as_a_due_value(word: str, run) -> None:
    result = run("when", word)
    assert result.code == 1
    assert result.err.startswith(f"tq: Unrecognized due time {word!r}. Use ")
    assert result.out == ""


@pytest.mark.parametrize("argv", [["1", "--due"], ["dup", "1", "--due"]])
@pytest.mark.parametrize("word", ["-1h", "-0d"])
def test_by_id_commands_read_a_dash_digit_due_value_as_a_due_value(
    argv: list[str], word: str, run
) -> None:
    assert run("add", "call").code == 0
    result = run(*argv, word)
    assert result.code == 1
    assert result.err.startswith(f"tq: Unrecognized due time {word!r}. Use ")
    assert stored_titles() == ["call"]


def test_a_dash_digit_word_among_other_due_words_is_part_of_the_due_value(run) -> None:
    result = run("add", "call", "--due", "tomorrow", "-1h")
    assert result.code == 1
    assert result.err.startswith("tq: Unrecognized due time 'tomorrow -1h'. Use ")


@pytest.mark.parametrize(
    ("words", "title"),
    [
        (["-5", "degrees", "outside"], "-5 degrees outside"),
        (["-5degrees"], "-5degrees"),
        (["call", "-1h", "mom"], "call -1h mom"),
    ],
)
def test_a_dash_digit_word_that_is_not_part_of_a_due_value_is_a_title_word(
    words: list[str], title: str, run
) -> None:
    result = run("add", *words)
    assert result.code == 0, result.err
    assert stored_titles() == [title]


def test_other_words_starting_with_a_dash_are_still_options(run) -> None:
    result = run("add", "-x", "marks", "the", "spot")
    assert result.code == 2
    assert stored_titles() == []


@pytest.mark.parametrize("word", ["-pizza", "-plow", "-phigh", "-hot", "-pa", "-hi"])
def test_a_word_that_starts_with_a_known_short_option_is_refused_with_the_title_hint(
    word: str, run
) -> None:
    result = run("add", word, "slices")
    assert result.code == 2
    assert result.out == ""
    assert result.err.startswith("usage: tq add ")
    assert f"tq add: error: unrecognized arguments: {word}" in result.err
    title_hint = f"tq add: if '{word}' is part of the title, write -- before the title words.\n"
    priority_hint = "tq add: for a priority, write -p high (with a space).\n"
    if word.startswith("-p"):
        assert result.err.endswith(title_hint + priority_hint)
    else:
        assert result.err.endswith(title_hint)
    assert stored_titles() == []


def test_a_short_option_lookalike_among_title_words_is_refused_before_the_database(run) -> None:
    result = run("add", "buy", "-pizza", "tonight")
    assert result.code == 2
    assert "tq add: if '-pizza' is part of the title" in result.err
    assert stored_titles() == []


def test_a_short_option_lookalike_after_a_priority_option_is_refused(run) -> None:
    result = run("add", "-p", "high", "-hot", "soup")
    assert result.code == 2
    assert "tq add: if '-hot' is part of the title" in result.err
    assert stored_titles() == []


def test_a_short_option_lookalike_after_the_separator_is_stored(run) -> None:
    assert run("add", "--", "-pizza", "-plow", "-hot").code == 0
    assert stored_titles() == ["-pizza -plow -hot"]


@pytest.mark.parametrize(
    "argv",
    [
        ["call", "-p", "high"],
        ["call", "--priority", "high"],
        ["call", "--priority=high"],
        ["-p", "high", "call"],
        ["--priority=high", "-5", "degrees"],
    ],
)
def test_the_real_priority_options_still_work(argv: list[str], run) -> None:
    result = run("add", *argv)
    assert result.code == 0, result.err
    assert " high " in run("list").out


def test_the_value_after_a_separate_priority_option_is_not_taken_for_a_title_word(run) -> None:
    result = run("add", "call", "-p", "low")
    assert result.code == 0, result.err
    assert stored_titles() == ["call"]


def test_the_priority_option_still_works_beside_a_dash_digit_title_word(run) -> None:
    result = run("add", "-5", "degrees", "-p", "high")
    assert result.code == 0, result.err
    assert stored_titles() == ["-5 degrees"]
