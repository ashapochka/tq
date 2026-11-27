"""Tests of the command line rules of group 3: abbreviations, dash titles, long IDs, no command.

They run ``cli.main`` in-process, as ``test_cli.py`` does.
"""

import io
import sqlite3
from datetime import UTC, datetime

import pytest

from support.configuration import configured_settings
from tq import cli
from tq.storage.environment import Environment
from tq.storage.paths import database_path

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()
LONG_ID = "1234567890" * 440  # 4400 digits, more than Python reads as an int by default


class Result:
    def __init__(self, code: int, out: str, err: str) -> None:
        self.code, self.out, self.err = code, out, err


@pytest.fixture
def run(capsys: pytest.CaptureFixture[str]):
    def _run(*argv: str, stdin: str = "") -> Result:
        code = cli.main(list(argv), io.StringIO(stdin), NOW, SETTINGS)
        captured = capsys.readouterr()
        return Result(code, captured.out, captured.err)

    return _run


def stored_titles() -> list[str]:
    path = database_path(Environment.of_this_process(), SETTINGS)
    if not path.exists():
        return []
    connection = sqlite3.connect(path)
    try:
        return [row[0] for row in connection.execute("SELECT title FROM tasks ORDER BY id")]
    finally:
        connection.close()


# --- abbreviations are refused (D-06) ----------------------------------------------


@pytest.mark.parametrize(
    ("argv", "word"),
    [
        (["add", "report", "--pri", "high"], "--pri"),
        (["add", "report", "--du", "+1h"], "--du"),
        (["add", "report", "--he"], "--he"),
        (["list", "--don"], "--don"),
        (["list", "--bi"], "--bi"),
        (["list", "--he"], "--he"),
        (["done", "--he", "1"], "--he"),
        (["rm", "--he", "1"], "--he"),
        (["restore", "--he", "1"], "--he"),
        (["when", "--he"], "--he"),
    ],
)
def test_an_abbreviated_option_is_a_usage_error_naming_it(argv: list[str], word: str, run) -> None:
    run("add", "buy milk")
    result = run(*argv)
    assert result.code == 2
    assert result.out == ""
    assert result.err.startswith("usage: tq")
    assert word in result.err
    assert stored_titles() == ["buy milk"]


def test_options_written_in_full_still_work(run) -> None:
    assert run("add", "report", "--priority", "high", "--due", "+1h").code == 0
    assert run("list", "--done").code == 0
    assert run("add", "--help").code == 0


# --- a title that starts with a dash (F-02) ------------------------------------------


def test_a_single_dash_word_that_is_not_an_option_gets_the_title_hint(run) -> None:
    result = run("add", "-x", "marks", "the", "spot")
    assert result.code == 2
    assert result.err == (
        "usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]\n"
        "tq add: error: unrecognized arguments: -x\n"
        "tq add: if '-x' is part of the title, write -- before the title words.\n"
    )
    assert stored_titles() == []


def test_the_title_hint_names_the_first_unrecognized_word(run) -> None:
    result = run("add", "call", "-y", "-x")
    assert result.code == 2
    assert "tq add: if '-y' is part of the title, write -- before the title words." in result.err


@pytest.mark.parametrize("argv", [["--urgent", "call"], ["report", "--pri", "high"]])
def test_an_unknown_word_with_two_dashes_gets_no_title_hint(argv: list[str], run) -> None:
    result = run("add", *argv)
    assert result.code == 2
    assert "unrecognized arguments" in result.err
    assert "part of the title" not in result.err


def test_the_title_hint_is_for_a_first_word_with_one_dash_only(run) -> None:
    result = run("add", "--urgent", "-x")
    assert result.code == 2
    assert "part of the title" not in result.err


def test_a_title_starting_with_a_dash_after_the_separator_is_stored(run) -> None:
    assert run("add", "--", "-x", "marks", "the", "spot").code == 0
    assert stored_titles() == ["-x marks the spot"]


# --- a task ID of any length (D-10) ---------------------------------------------------


@pytest.mark.parametrize("command", ["done", "rm", "restore"])
def test_an_id_of_thousands_of_digits_is_an_unknown_id(command: str, run) -> None:
    run("add", "first")
    result = run(command, LONG_ID)
    assert result.code == 1
    assert result.out == ""
    assert result.err == f"tq: There is no task #{LONG_ID}.\n"
    assert run("list").out == "#1  -  -  first\n"


@pytest.mark.parametrize("command", ["done", "rm", "restore"])
def test_a_long_id_made_of_a_one_and_zeros_is_named_with_every_zero(command: str, run) -> None:
    long_id = "1" + "0" * 4400
    result = run(command, long_id)
    assert result.code == 1
    assert result.err == f"tq: There is no task #{long_id}.\n"


def test_a_long_id_is_named_among_the_others_in_the_order_given(run) -> None:
    result = run("rm", "7", LONG_ID, "3")
    assert result.code == 1
    assert result.err == (
        f"tq: There is no task #7. There is no task #{LONG_ID}. There is no task #3.\n"
    )


def test_a_long_id_changes_no_task_named_beside_it(run) -> None:
    run("add", "first")
    assert run("done", "1", LONG_ID).code == 1
    assert run("list").out == "#1  -  -  first\n"


def test_leading_zeros_are_left_out_of_the_name(run) -> None:
    assert run("done", "007").err == "tq: There is no task #7.\n"
    assert run("rm", f"000{LONG_ID}").err == f"tq: There is no task #{LONG_ID}.\n"


def test_a_hash_before_a_long_id_is_accepted(run) -> None:
    assert run("done", f"#{LONG_ID}").err == f"tq: There is no task #{LONG_ID}.\n"


# --- no command, and the version (F-03, F-04) ------------------------------------------


def test_tq_alone_prints_the_help_on_standard_error_and_exits_two(run) -> None:
    expected = run("--help").out
    result = run()
    assert result.code == 2
    assert result.out == ""
    assert result.err == expected
    for command in ("add", "list", "done", "rm", "restore", "when"):
        assert f"  {command} " in result.err


def test_version_prints_the_program_name_and_the_configured_version(run) -> None:
    result = run("--version")
    assert result.code == 0
    assert result.out == f"{SETTINGS.command} {SETTINGS.version}\n"
    assert result.err == ""


def test_help_lists_the_version_option(run) -> None:
    assert "--version" in run("--help").out
