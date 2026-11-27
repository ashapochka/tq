"""Tests of the hints the command line layer adds to errors (ADR-16 rules 1 and 2).

The domain and service name no command and no option; ``add``, ``when`` and ``done`` word
their own advice. The text ``add`` and ``done`` print is the same as before the move.
"""

import io
from datetime import UTC, datetime

import pytest

from support.configuration import configured_settings
from tq import cli
from tq.domain.due import ACCEPTED_FORMS_HELP

SETTINGS = configured_settings()
TEN_AM = datetime(2026, 11, 24, 10, 0, tzinfo=UTC)
TITLE_FIRST = "If the rest is your title, put the title first, or write -- after the due time."


class Result:
    def __init__(self, code: int, out: str, err: str) -> None:
        self.code, self.out, self.err = code, out, err


@pytest.fixture
def run(capsys: pytest.CaptureFixture[str]):
    def _run(*argv: str) -> Result:
        code = cli.main(list(argv), io.StringIO(""), TEN_AM, SETTINGS)
        captured = capsys.readouterr()
        return Result(code, captured.out, captured.err)

    return _run


def test_add_today_after_the_default_time_asks_for_a_time_with_an_add_example(run) -> None:
    result = run("add", "review", "--due", "today")
    assert result.code == 1
    assert result.err == (
        "tq: Today at 09:00 has already passed. Give a time, for example: --due today 17:00.\n"
    )


def test_when_today_after_the_default_time_asks_for_a_time_with_a_when_example(run) -> None:
    result = run("when", "today")
    assert result.code == 1
    assert result.err == (
        "tq: Today at 09:00 has already passed. Give a time, for example: tq when today 17:00.\n"
    )


def test_add_with_swallowed_title_words_advises_putting_the_title_first(run) -> None:
    result = run("add", "--due", "tomorrow", "9am", "call", "dentist")
    assert result.code == 1
    assert result.err == (
        "tq: Unrecognized due time 'tomorrow 9am call dentist'. "
        f"Use {ACCEPTED_FORMS_HELP}. Only 'tomorrow 9am' reads as a due time. {TITLE_FIRST}\n"
    )


def test_when_with_more_words_than_a_due_time_gives_no_advice_about_a_title(run) -> None:
    result = run("when", "tomorrow", "9am", "call")
    assert result.code == 1
    assert result.err == (
        "tq: Unrecognized due time 'tomorrow 9am call'. "
        f"Use {ACCEPTED_FORMS_HELP}. Only 'tomorrow 9am' reads as a due time.\n"
    )


def test_done_on_a_task_in_the_bin_says_how_to_restore_it(run) -> None:
    run("add", "old")
    run("rm", "1")
    result = run("done", "1")
    assert result.code == 1
    assert result.err == "tq: Task #1 is in the bin; restore it first with: tq restore 1\n"


def test_done_on_several_tasks_in_the_bin_names_each_restore_command(run) -> None:
    for title in ("a", "b"):
        run("add", title)
    run("rm", "1", "2")
    result = run("done", "1", "2")
    assert result.code == 1
    assert result.err == (
        "tq: Task #1 is in the bin; restore it first with: tq restore 1. "
        "Task #2 is in the bin; restore it first with: tq restore 2\n"
    )
