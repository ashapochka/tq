"""Tests of the ``purge`` command's texts and its order of checks (design D8)."""

import io
import sqlite3

import pytest

from support.cli_runner import NOW, SETTINGS
from tq import cli
from tq.domain.errors import TqError
from tq.domain.task import Priority, Task
from tq.storage.environment import Environment
from tq.storage.paths import database_path

BIN_LINE = "#1  -  Tue 24 Nov 08:00  buy milk"
QUESTION_ONE = "Erase 1 task for good? [y/N] "


class Terminal(io.StringIO):
    """Standard input at a terminal: ``isatty()`` is true."""

    def isatty(self) -> bool:
        return True


class Unread(io.StringIO):
    """Standard input that must never be read."""

    def __init__(self, terminal: bool) -> None:
        super().__init__("")
        self._terminal = terminal

    def isatty(self) -> bool:
        return self._terminal

    def readline(self, size: int = -1, /) -> str:
        raise AssertionError("the command read standard input")


class Interrupted(Terminal):
    def readline(self, size: int = -1, /) -> str:
        raise KeyboardInterrupt


def run_cli(*argv: str) -> int:
    return cli.main(list(argv), io.StringIO(""), NOW, SETTINGS)


def purge(argv: list[str], stdin: io.StringIO) -> int:
    from tq.cli.purge import purge_command

    return purge_command(argv, stdin, NOW, SETTINGS)


@pytest.fixture
def milk_in_bin() -> None:
    assert run_cli("add", "buy milk") == 0
    assert run_cli("rm", "1") == 0


@pytest.fixture
def two_in_bin() -> None:
    for title in ("first", "second"):
        assert run_cli("add", title) == 0
    assert run_cli("rm", "1", "2") == 0


def stored_titles() -> list[str]:
    connection = sqlite3.connect(database_path(Environment.of_this_process(), SETTINGS))
    try:
        rows = connection.execute("SELECT title FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()
    return [row[0] for row in rows]


# --- the texts -----------------------------------------------------------------


def test_the_question_for_one_task() -> None:
    from tq.cli.purge import format_purge_question

    assert format_purge_question(1) == "Erase 1 task for good? [y/N] "


def test_the_question_for_several_tasks() -> None:
    from tq.cli.purge import format_purge_question

    assert format_purge_question(2) == "Erase 2 tasks for good? [y/N] "


def test_the_erased_line() -> None:
    from tq.cli.purge import format_erased

    task = Task(id=3, title="buy milk", due=None, created=NOW, priority=Priority.MEDIUM)
    assert format_erased(task) == "erased #3  buy milk"


def test_the_refusal_for_one_task_not_in_the_bin() -> None:
    from tq.cli.purge import format_task_not_in_bin

    expected = "Task #2 is not in the bin; remove it first with: tq rm 2"
    assert format_task_not_in_bin("tq", [2]) == expected


def test_the_refusal_for_several_tasks_is_one_hint_in_the_order_given() -> None:
    from tq.cli.purge import format_task_not_in_bin

    assert format_task_not_in_bin("tq", [2, 1]) == (
        "Tasks #2 and #1 are not in the bin; remove them first with: tq rm 2 1"
    )
    assert format_task_not_in_bin("tq", [3, 1, 2]) == (
        "Tasks #3, #1 and #2 are not in the bin; remove them first with: tq rm 3 1 2"
    )


def test_the_error_texts() -> None:
    from tq.cli.purge import NO_TERMINAL, NOTHING_ERASED

    assert NOTHING_ERASED == "Nothing erased."
    assert NO_TERMINAL == (
        "Nothing erased: purge asks before it erases, and standard input is not a terminal. "
        "Add --yes to erase without asking."
    )


# --- the command line ------------------------------------------------------------


def test_ids_with_all_are_a_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stop:
        purge(["--yes", "--all", "1"], Unread(terminal=True))
    assert stop.value.code == 2
    assert "tq purge: error: give task IDs or --all, not both" in capsys.readouterr().err


def test_no_ids_and_no_all_is_a_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stop:
        purge(["--yes"], Unread(terminal=True))
    assert stop.value.code == 2
    err = capsys.readouterr().err
    assert "tq purge: error: give task IDs, or --all for every task in the bin" in err


# --- the order of checks -----------------------------------------------------------


def test_yes_erases_without_printing_the_tasks_or_asking(
    milk_in_bin, capsys: pytest.CaptureFixture[str]
) -> None:
    assert purge(["--yes", "1"], Unread(terminal=False)) == 0
    assert capsys.readouterr().out == "erased #1  buy milk\n"
    assert stored_titles() == []


def test_short_yes_erases_too(milk_in_bin, capsys: pytest.CaptureFixture[str]) -> None:
    assert purge(["-y", "#1"], Unread(terminal=False)) == 0
    assert capsys.readouterr().out == "erased #1  buy milk\n"


def test_the_answer_y_shows_the_tasks_asks_and_erases(
    milk_in_bin, capsys: pytest.CaptureFixture[str]
) -> None:
    assert purge(["1"], Terminal("y\n")) == 0
    captured = capsys.readouterr()
    assert captured.err == f"{BIN_LINE}\n{QUESTION_ONE}"
    assert captured.out == "erased #1  buy milk\n"
    assert stored_titles() == []


def test_the_answer_is_trimmed_and_any_letter_case(milk_in_bin) -> None:
    assert purge(["1"], Terminal("  YES \n")) == 0
    assert stored_titles() == []


def test_another_answer_erases_nothing(milk_in_bin, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(TqError, match=r"^Nothing erased\.$"):
        purge(["1"], Terminal("no\n"))
    captured = capsys.readouterr()
    assert captured.err == f"{BIN_LINE}\n{QUESTION_ONE}"
    assert captured.out == ""
    assert stored_titles() == ["buy milk"]


def test_an_empty_answer_erases_nothing(milk_in_bin) -> None:
    with pytest.raises(TqError, match=r"^Nothing erased\.$"):
        purge(["1"], Terminal("\n"))
    assert stored_titles() == ["buy milk"]


def test_the_end_of_input_prints_a_line_break_before_the_error(
    milk_in_bin, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(TqError, match=r"^Nothing erased\.$"):
        purge(["1"], Terminal(""))
    captured = capsys.readouterr()
    assert captured.err == f"{BIN_LINE}\n{QUESTION_ONE}\n"
    assert captured.out == ""
    assert stored_titles() == ["buy milk"]


class FlushOnlyOutput(io.StringIO):
    """Standard error that shows text only after ``flush()``.

    The question has no line break, so even a line-buffered terminal would hold it back
    until a flush.
    """

    def __init__(self) -> None:
        super().__init__()
        self.shown = ""
        self._pending = ""

    def write(self, text: str, /) -> int:
        self._pending += text
        return len(text)

    def flush(self) -> None:
        self.shown += self._pending
        self._pending = ""


class AnswersAfterCheck(Terminal):
    """A terminal whose ``readline`` records what the user could see by then."""

    def __init__(self, output: FlushOnlyOutput) -> None:
        super().__init__("n\n")
        self._output = output
        self.seen_at_read = ""

    def readline(self, size: int = -1, /) -> str:
        self.seen_at_read = self._output.shown
        return super().readline(size)


def test_the_question_is_flushed_before_the_answer_is_read(
    milk_in_bin, monkeypatch: pytest.MonkeyPatch
) -> None:
    output = FlushOnlyOutput()
    monkeypatch.setattr("sys.stderr", output)
    stdin = AnswersAfterCheck(output)
    with pytest.raises(TqError, match=r"^Nothing erased\.$"):
        purge(["1"], stdin)
    assert stdin.seen_at_read.endswith(QUESTION_ONE)


def test_ctrl_c_at_the_question_erases_nothing(milk_in_bin) -> None:
    with pytest.raises(KeyboardInterrupt):
        purge(["1"], Interrupted())
    assert stored_titles() == ["buy milk"]


def test_without_a_terminal_it_refuses_and_prints_nothing(
    milk_in_bin, capsys: pytest.CaptureFixture[str]
) -> None:
    from tq.cli.purge import NO_TERMINAL

    with pytest.raises(TqError) as refusal:
        purge(["1"], Unread(terminal=False))
    assert str(refusal.value) == NO_TERMINAL
    assert capsys.readouterr().out == ""
    assert stored_titles() == ["buy milk"]


def test_an_unknown_id_is_refused_before_the_terminal_check(milk_in_bin) -> None:
    with pytest.raises(TqError, match=r"^There is no task #7\.$"):
        purge(["7"], Unread(terminal=False))


def test_a_task_not_in_the_bin_is_refused_before_the_terminal_check() -> None:
    assert run_cli("add", "buy milk") == 0
    with pytest.raises(TqError) as refusal:
        purge(["1"], Unread(terminal=False))
    assert str(refusal.value) == "Task #1 is not in the bin; remove it first with: tq rm 1"


def test_a_task_not_in_the_bin_is_refused_with_yes_too(two_in_bin) -> None:
    assert run_cli("restore", "2") == 0
    with pytest.raises(TqError) as refusal:
        purge(["--yes", "1", "2"], Unread(terminal=False))
    assert str(refusal.value) == "Task #2 is not in the bin; remove it first with: tq rm 2"
    assert stored_titles() == ["first", "second"]


def test_an_empty_bin_with_all_asks_nothing_at_a_terminal(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert run_cli("add", "buy milk") == 0
    capsys.readouterr()
    assert purge(["--all"], Unread(terminal=True)) == 0
    assert capsys.readouterr().out == "Nothing in the bin.\n"


def test_an_empty_bin_with_all_needs_no_terminal(capsys: pytest.CaptureFixture[str]) -> None:
    assert purge(["--all"], Unread(terminal=False)) == 0
    assert capsys.readouterr().out == "Nothing in the bin.\n"


def test_the_tasks_and_the_erased_lines_keep_the_order_given(
    two_in_bin, capsys: pytest.CaptureFixture[str]
) -> None:
    assert purge(["2", "1"], Terminal("y\n")) == 0
    captured = capsys.readouterr()
    shown = captured.err.splitlines()
    assert shown[0].endswith("  second")
    assert shown[1].endswith("  first")
    assert shown[2] == "Erase 2 tasks for good? [y/N] "
    assert captured.out.splitlines() == ["erased #2  second", "erased #1  first"]


def test_a_repeated_id_counts_once(milk_in_bin, capsys: pytest.CaptureFixture[str]) -> None:
    assert purge(["--yes", "1", "1"], Unread(terminal=False)) == 0
    assert capsys.readouterr().out == "erased #1  buy milk\n"
