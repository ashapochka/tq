"""Tests of the done, rm and restore commands and the list views, as the command line sees them."""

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


class Result:
    def __init__(self, code: int, out: str, err: str) -> None:
        self.code, self.out, self.err = code, out, err


@pytest.fixture
def run(capsys: pytest.CaptureFixture[str]):
    def _run(*argv: str) -> Result:
        code = cli.main(list(argv), io.StringIO(""), NOW, SETTINGS)
        captured = capsys.readouterr()
        return Result(code, captured.out, captured.err)

    return _run


@pytest.fixture
def three(run) -> None:
    for title in ("first", "second", "third"):
        assert run("add", title).code == 0


def stored_states() -> list[tuple[int, bool, bool]]:
    connection = sqlite3.connect(database_path(Environment.of_this_process(), SETTINGS))
    try:
        rows = connection.execute(
            "SELECT id, completed_utc IS NOT NULL, removed_utc IS NOT NULL FROM tasks ORDER BY id"
        ).fetchall()
    finally:
        connection.close()
    return [(row[0], bool(row[1]), bool(row[2])) for row in rows]


def test_done_prints_a_line_per_task_and_exits_zero(run, three) -> None:
    result = run("done", "1", "3")
    assert result.code == 0
    assert result.out == "done #1  first\ndone #3  third\n"
    assert result.err == ""
    assert stored_states() == [(1, True, False), (2, False, False), (3, True, False)]


def test_the_hash_form_is_accepted(run, three) -> None:
    assert run("done", "#2").out == "done #2  second\n"


def test_rm_prints_how_to_restore_and_asks_nothing(run, three) -> None:
    result = run("rm", "2")
    assert result.code == 0
    assert result.out == "removed #2  second  (restore with: tq restore 2)\n"
    assert stored_states()[1] == (2, False, True)


def test_restore_prints_a_line_per_task(run, three) -> None:
    run("rm", "1", "2")
    result = run("restore", "1", "2")
    assert result.code == 0
    assert result.out == "restored #1  first\nrestored #2  second\n"
    assert stored_states() == [(1, False, False), (2, False, False), (3, False, False)]


def test_repeating_a_command_says_so_and_exits_zero(run, three) -> None:
    run("done", "1")
    run("rm", "2")
    assert run("done", "1").out == "#1 is already done\n"
    assert run("rm", "2").out == "#2 is already in the bin\n"
    assert run("restore", "1").out == "#1 is not in the bin\n"
    assert run("done", "1").code == 0


@pytest.mark.parametrize("command", ["done", "rm", "restore"])
def test_an_unknown_id_is_refused_with_exit_code_1_and_changes_nothing(
    run, three, command: str
) -> None:
    result = run(command, "1", "7")
    assert result.code == 1
    assert result.out == ""
    assert result.err == "tq: There is no task #7.\n"
    assert stored_states() == [(1, False, False), (2, False, False), (3, False, False)]


def test_done_on_a_task_in_the_bin_is_refused(run, three) -> None:
    run("rm", "2")
    result = run("done", "1", "2")
    assert result.code == 1
    assert result.err == "tq: Task #2 is in the bin; restore it first with: tq restore 2\n"
    assert stored_states()[0] == (1, False, False)


@pytest.mark.parametrize("command", ["done", "rm", "restore"])
@pytest.mark.parametrize("words", [[], ["milk"], ["1", "x"], ["-1"]])
def test_missing_or_bad_ids_are_a_usage_error_with_exit_code_2(
    run, three, command: str, words: list[str]
) -> None:
    result = run(command, *words)
    assert result.code == 2
    assert result.out == ""
    assert "usage" in result.err.lower()
    assert stored_states() == [(1, False, False), (2, False, False), (3, False, False)]


def test_the_list_views_are_selected_by_options(run, three) -> None:
    run("done", "1")
    run("rm", "2")
    assert run("list").out == "#3  -  -  third\n"
    assert run("list", "--done").out == "#1  -  Tue 24 Nov 08:00  first\n"
    assert run("list", "--bin").out == "#2  -  Tue 24 Nov 08:00  second\n"


def test_each_empty_view_prints_its_own_message(run) -> None:
    assert run("list").out == "No tasks.\n"
    assert run("list", "--done").out == "No done tasks.\n"
    assert run("list", "--bin").out == "Nothing in the bin.\n"


def test_both_views_at_once_is_a_usage_error(run, three) -> None:
    result = run("list", "--done", "--bin")
    assert result.code == 2
    assert result.out == ""


def test_undo_command_refuses_a_task_in_the_bin(three) -> None:
    from tq.cli.changes import undo_command
    from tq.domain.errors import TqError

    cli.main(["done", "1"], io.StringIO(""), NOW, SETTINGS)
    cli.main(["rm", "1"], io.StringIO(""), NOW, SETTINGS)
    with pytest.raises(TqError) as caught:
        undo_command(["1"], io.StringIO(""), NOW, SETTINGS)
    assert str(caught.value) == "Task #1 is in the bin; restore it first with: tq restore 1"


def test_the_help_lists_the_new_commands(run) -> None:
    out = run("--help").out
    for command in ("done", "undo", "rm", "restore", "purge"):
        assert f"  {command} " in out
