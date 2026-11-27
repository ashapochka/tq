"""Tests of the command line layer: arguments, prompting, printing and exit codes."""

import io
import sqlite3
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq import cli
from tq.render import TITLE_FIRST_HINT
from tq.storage import configuration
from tq.storage.environment import Environment
from tq.storage.paths import database_path

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()


class Result:
    """What a command did: its exit code and what it printed."""

    def __init__(self, code: int, out: str, err: str) -> None:
        self.code, self.out, self.err = code, out, err


@pytest.fixture
def run(capsys: pytest.CaptureFixture[str]):
    def _run(*argv: str, stdin: str = "") -> Result:
        code = cli.main(list(argv), io.StringIO(stdin), NOW, SETTINGS)
        captured = capsys.readouterr()
        return Result(code, captured.out, captured.err)

    return _run


def stored() -> list[sqlite3.Row]:
    path = database_path(Environment.of_this_process(), SETTINGS)
    if not path.exists():
        return []
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


# --- the title -------------------------------------------------------------


def test_title_words_are_joined_with_single_spaces(run) -> None:
    result = run("add", "write", "report")
    assert result.code == 0
    assert [row["title"] for row in stored()] == ["write report"]
    assert result.out == "added #1  write report\n"
    assert result.err == ""


def test_a_single_quoted_argument_may_contain_an_apostrophe(run) -> None:
    run("add", "don't forget milk")
    assert [row["title"] for row in stored()] == ["don't forget milk"]


def test_priority_may_come_between_title_words(run) -> None:
    run("add", "call", "-p", "h", "dentist")
    (row,) = stored()
    assert (row["title"], row["priority"]) == ("call dentist", 1)


def test_title_words_after_due_words_are_read_as_part_of_the_due_text(run) -> None:
    # --due takes every following word up to the next option; this is the first-version
    # behavior that flexible-due-input deliberately changed.
    result = run("add", "call", "--due", "+2h", "dentist")
    assert result.code == 1
    assert "--" in result.err
    assert stored() == []


def test_double_dash_allows_a_title_that_starts_with_a_dash(run) -> None:
    run("add", "--", "--weird", "title")
    assert [row["title"] for row in stored()] == ["--weird title"]


# --- the Title prompt ------------------------------------------------------


def test_missing_title_is_asked_for_and_read_without_shell_interpretation(run) -> None:
    result = run("add", stdin="call mom & dad\n")
    assert result.code == 0
    assert "Title:" in result.out
    assert [row["title"] for row in stored()] == ["call mom & dad"]


@pytest.mark.parametrize("typed", ["\n", "   \n", ""])
def test_an_empty_answer_at_the_prompt_is_an_error_naming_the_missing_title(
    typed: str,
    run,
) -> None:
    result = run("add", stdin=typed)
    assert result.code == 1
    assert result.err == "tq: A title is required.\n"
    assert stored() == []


def test_the_prompt_is_also_used_when_only_options_are_given(run) -> None:
    result = run("add", "--due", "+1h", stdin="\n")
    assert result.code == 1
    assert stored() == []


def test_interrupting_the_prompt_stops_cleanly_and_stores_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    class Interrupted(io.StringIO):
        def readline(self, size: int = -1) -> str:
            raise KeyboardInterrupt

    code = cli.main(["add"], Interrupted(), NOW, SETTINGS)
    assert code == 130
    assert stored() == []
    assert capsys.readouterr().err.count("\n") <= 1


# --- the confirmation ------------------------------------------------------


def test_confirmation_without_a_due_time_has_no_due_part(run) -> None:
    assert run("add", "buy", "milk").out == "added #1  buy milk\n"


def test_confirmation_with_a_due_time_shows_it_in_local_time(run) -> None:
    result = run("add", "write", "report", "--due", "2026-11-25 09:00")
    assert result.out == "added #1  write report  (due Wed 25 Nov 09:00)\n"


def test_ids_in_confirmations_count_up(run) -> None:
    assert run("add", "a").out.startswith("added #1")
    assert run("add", "b").out.startswith("added #2")


# --- errors: one line, non-zero exit, nothing written ----------------------


@pytest.mark.parametrize(
    ("argv", "stdin", "fragment"),
    [
        (["add", "--due", "+1h"], "\n", "title is required"),
        (["add", "x", "--due", "2020-01-01 09:00"], "", "past"),
        (["add", "x", "--due", "+0m"], "", "future"),
        (["add", "x", "--due", "tomorrow at 9"], "", "YYYY-MM-DD HH:MM"),
        (["add", "x", "--due", "2026-13-45 25:99"], "", "not a real"),
    ],
)
def test_user_errors_print_one_line_exit_one_and_write_nothing(
    argv: list[str],
    stdin: str,
    fragment: str,
    run,
) -> None:
    result = run(*argv, stdin=stdin)
    assert result.code == 1
    assert result.out.replace("Title: ", "") == ""
    assert len(result.err.splitlines()) == 1
    assert result.err.startswith("tq: ")
    assert fragment in result.err
    assert stored() == []


def test_a_data_directory_under_mnt_is_one_error_line_and_exit_one(
    run,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", "/mnt/tq-test-nonexistent")
    result = run("add", "x")
    assert result.code == 1
    assert len(result.err.splitlines()) == 1
    assert "/mnt" in result.err
    assert not Path("/mnt/tq-test-nonexistent").exists()


# --- usage errors and help -------------------------------------------------


def test_no_command_prints_usage_and_exits_two(run) -> None:
    result = run()
    assert result.code == 2
    assert "usage" in result.err.lower()


def test_unknown_command_exits_two_and_names_it(run) -> None:
    result = run("remove", "3")
    assert result.code == 2
    assert "remove" in result.err


def test_help_lists_the_add_command_and_exits_zero(run) -> None:
    result = run("--help")
    assert result.code == 0
    assert "add" in result.out


def test_add_help_describes_the_due_option_and_exits_zero(run) -> None:
    result = run("add", "--help")
    assert result.code == 0
    assert "--due" in result.out


def test_due_without_a_value_is_a_usage_error_and_stores_nothing(run) -> None:
    result = run("add", "x", "--due")
    assert result.code == 2
    assert stored() == []


# --- the installed entry point ---------------------------------------------


def test_run_passes_the_real_command_line_and_exits_with_the_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys, "argv", ["tq", "add", "from", "run"])
    with pytest.raises(SystemExit) as caught:
        cli.run()
    assert caught.value.code == 0
    assert [row["title"] for row in stored()] == ["from run"]
    assert stored()[0]["created_utc"] >= int(datetime(2026, 1, 1, tzinfo=UTC).timestamp())


def test_run_reports_an_unreadable_configuration_file_in_one_line_under_the_program_name(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    data_home: Path,
) -> None:
    missing = tmp_path / "gone.toml"
    monkeypatch.setattr(configuration, "CONFIGURATION_FILE", missing)
    monkeypatch.setattr(sys, "argv", ["/usr/local/bin/tqx", "list"])
    with pytest.raises(SystemExit) as caught:
        cli.run()
    assert caught.value.code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == (
        f"tqx: cannot use the configuration file {missing}: it does not exist. "
        f"Reinstall {SETTINGS.command}.\n"
    )
    assert not data_home.exists()


def test_run_names_the_package_when_the_program_name_is_empty(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    missing = tmp_path / "gone.toml"
    monkeypatch.setattr(configuration, "CONFIGURATION_FILE", missing)
    monkeypatch.setattr(sys, "argv", ["", "list"])
    with pytest.raises(SystemExit) as caught:
        cli.run()
    assert caught.value.code == 1
    assert capsys.readouterr().err == (
        f"{SETTINGS.command}: cannot use the configuration file {missing}: "
        f"it does not exist. Reinstall {SETTINGS.command}.\n"
    )


# --- local time ------------------------------------------------------------


def test_confirmation_follows_the_time_zone_while_the_stored_moment_does_not(
    run, monkeypatch: pytest.MonkeyPatch
) -> None:
    shown = []
    for zone in ("UTC", "Etc/GMT-3"):  # the second is UTC+03:00
        monkeypatch.setenv("TZ", zone)
        time.tzset()
        shown.append(run("add", "same", "moment", "--due", "+2h").out)

    assert shown == [
        "added #1  same moment  (due Tue 24 Nov 10:00)\n",
        "added #2  same moment  (due Tue 24 Nov 13:00)\n",
    ]
    first, second = stored()
    assert first["due_utc"] == second["due_utc"] == int(NOW.timestamp()) + 2 * 3600


# --- priority ---------------------------------------------------------------


def priorities() -> list[int]:
    return [row["priority"] for row in stored()]


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["add", "call", "dentist", "--priority", "high"], 1),
        (["add", "call", "dentist", "-p", "L"], 3),
        (["add", "call", "dentist", "-p", "1"], 1),
        (["add", "call", "dentist", "-p", "Medium"], 2),
        (["add", "-p", "h", "call", "dentist"], 1),
        (["add", "call", "-p", "h", "dentist"], 1),
        (["add", "call", "dentist"], 2),
    ],
)
def test_the_priority_option_sets_the_priority_wherever_it_is_placed(
    argv: list[str], expected: int, run
) -> None:
    result = run(*argv)
    assert result.code == 0, result.err
    assert priorities() == [expected]
    assert [row["title"] for row in stored()] == ["call dentist"]


def test_priority_and_due_time_together(run) -> None:
    run("add", "call", "dentist", "-p", "high", "--due", "+2h")
    (row,) = stored()
    assert row["priority"] == 1
    assert row["due_utc"] == int(NOW.timestamp()) + 2 * 3600


def test_priority_works_with_the_title_prompt(run) -> None:
    run("add", "-p", "low", stdin="from the prompt\n")
    (row,) = stored()
    assert (row["title"], row["priority"]) == ("from the prompt", 3)


@pytest.mark.parametrize("value", ["urgent", "4", "0", "-1", "", "hh"])
def test_an_invalid_priority_is_one_error_line_and_nothing_is_stored(value: str, run) -> None:
    result = run("add", "x", "-p", value)
    assert result.code == 1
    assert len(result.err.splitlines()) == 1
    assert result.err.startswith("tq: ")
    for accepted in ("high", "medium", "low"):
        assert accepted in result.err
    assert stored() == []


def test_a_priority_option_without_a_value_is_a_usage_error(run) -> None:
    result = run("add", "x", "-p")
    assert result.code == 2
    assert stored() == []


@pytest.mark.parametrize(
    ("level", "tag"), [("high", "[high]"), ("l", "[low]"), ("1", "[high]"), ("3", "[low]")]
)
def test_the_confirmation_shows_a_non_default_priority(level: str, tag: str, run) -> None:
    assert run("add", "x", "-p", level).out == f"added #1  x  {tag}\n"


def test_the_confirmation_leaves_out_a_medium_priority(run) -> None:
    assert run("add", "x", "-p", "medium").out == "added #1  x\n"
    assert "[" not in run("add", "y").out


def test_the_confirmation_puts_the_priority_before_the_due_time(run) -> None:
    out = run("add", "x", "-p", "high", "--due", "2026-11-25 09:00").out
    assert out == "added #1  x  [high]  (due Wed 25 Nov 09:00)\n"


def test_add_help_describes_the_priority_option(run) -> None:
    result = run("add", "--help")
    assert "--priority" in result.out
    assert "high" in result.out


# --- flexible due input: several words, the separator, the preview ----------

WEDNESDAY_9AM = int(datetime(2026, 11, 25, 9, 0, tzinfo=UTC).timestamp())


def test_due_words_after_the_title_need_no_quotes(run) -> None:
    result = run("add", "call", "dentist", "--due", "tomorrow", "9am")
    assert result.code == 0, result.err
    (row,) = stored()
    assert (row["title"], row["due_utc"]) == ("call dentist", WEDNESDAY_9AM)


def test_due_words_before_the_title_are_separated_by_a_double_dash(run) -> None:
    result = run("add", "--due", "tomorrow", "9am", "--", "call", "dentist")
    assert result.code == 0, result.err
    (row,) = stored()
    assert (row["title"], row["due_utc"]) == ("call dentist", WEDNESDAY_9AM)


def test_due_words_before_the_title_without_a_separator_are_refused_before_any_prompt(run) -> None:
    result = run("add", "--due", "tomorrow", "9am", "call", "dentist")
    assert result.code == 1
    assert result.out == ""  # the title was not asked for
    assert len(result.err.splitlines()) == 1
    assert "--" in result.err
    assert stored() == []


def test_due_words_stop_at_the_next_option(run) -> None:
    run("add", "call", "dentist", "--due", "tomorrow", "9am", "-p", "high")
    (row,) = stored()
    assert (row["title"], row["due_utc"], row["priority"]) == ("call dentist", WEDNESDAY_9AM, 1)


def test_title_words_may_follow_the_due_words_after_another_option(run) -> None:
    run("add", "--due", "tomorrow", "9am", "-p", "high", "call", "dentist")
    (row,) = stored()
    assert (row["title"], row["due_utc"], row["priority"]) == ("call dentist", WEDNESDAY_9AM, 1)


def test_everything_after_a_double_dash_is_title(run) -> None:
    run("add", "--", "--due", "later")
    assert [row["title"] for row in stored()] == ["--due later"]


def test_a_due_text_in_one_quoted_argument_still_works(run) -> None:
    run("add", "x", "--due", "tomorrow 9am")
    assert [row["due_utc"] for row in stored()] == [WEDNESDAY_9AM]


def test_a_due_option_without_any_words_is_a_usage_error(run) -> None:
    assert run("add", "x", "--due").code == 2
    assert stored() == []


@pytest.mark.parametrize(
    ("due", "shown"),
    [
        ("fri 5pm", "Fri 27 Nov 17:00"),
        ("2026-11-25 09:00", "Wed 25 Nov 09:00"),
        ("2027-03-05 14:00", "Fri 5 Mar 2027 14:00"),  # the year appears only when it differs
        ("jan 5", "Tue 5 Jan 2027 09:00"),
        ("+2h", "Tue 24 Nov 10:00"),
    ],
)
def test_the_confirmation_names_the_weekday_and_date(due: str, shown: str, run) -> None:
    result = run("add", "x", "--due", due)
    assert result.out == f"added #1  x  (due {shown})\n"


def test_top_level_help_lists_the_when_command(run) -> None:
    assert "when" in run("--help").out


def test_add_help_lists_the_accepted_due_forms(run) -> None:
    out = run("add", "--help").out
    assert "tomorrow" in out
    assert "in 2 hours" in out


# --- tq when ----------------------------------------------------------------


def test_when_prints_how_the_words_are_read_and_writes_nothing(run, data_home: Path) -> None:
    result = run("when", "fri", "5pm")
    assert result.code == 0
    assert result.out == "Fri 27 Nov 17:00\n"
    assert result.err == ""
    # the database was not even opened
    assert not (data_home / SETTINGS.data_directory / SETTINGS.database_file).exists()


def test_when_accepts_one_quoted_argument(run) -> None:
    assert run("when", "tomorrow at 9am").out == "Wed 25 Nov 09:00\n"


def test_when_shows_the_year_only_when_it_differs(run) -> None:
    assert run("when", "2027-03-05", "14:00").out == "Fri 5 Mar 2027 14:00\n"


@pytest.mark.parametrize(
    "words", [["3/4", "10:00"], ["blah", "blah"], ["+0m"], ["tomorrow", "9am", "foo"], ["9"]]
)
def test_when_reports_exactly_the_error_that_add_reports(words: list[str], run) -> None:
    previewed = run("when", *words)
    added = run("add", "review", "--due", *words)
    assert previewed.code == added.code == 1
    # The same message, except that only `add` advises about the title (ADR-16 rule 2).
    assert previewed.err == added.err.replace(f" {TITLE_FIRST_HINT}", "")
    assert previewed.out == ""


def test_when_without_words_is_a_usage_error(run) -> None:
    assert run("when").code == 2


def test_when_help_exits_zero(run) -> None:
    result = run("when", "--help")
    assert result.code == 0
    assert "when" in result.out


# --- tq list -----------------------------------------------------------------


def test_list_with_no_tasks_says_so(run) -> None:
    result = run("list")
    assert (result.code, result.out, result.err) == (0, "No tasks.\n", "")


def test_list_prints_one_line_per_task_most_urgent_first(run) -> None:
    run("add", "errand", "-p", "low")
    run("add", "report", "-p", "high")
    run("add", "chores")
    run("add", "dated", "--due", "fri", "5pm")
    result = run("list")
    assert result.code == 0
    assert result.err == ""
    assert result.out.splitlines() == [
        "#2  high  -                 report",
        "#4  -     Fri 27 Nov 17:00  dated",
        "#3  -     -                 chores",
        "#1  low   -                 errand",
    ]


@pytest.mark.parametrize(
    ("add_args", "line"),
    [
        (
            ["call dentist", "-p", "high", "--due", "tomorrow", "9am"],
            "#1  high  Wed 25 Nov 09:00  call dentist",
        ),
        (["buy milk"], "#1  -  -  buy milk"),
        (["call mom & dad (urgent!)"], "#1  -  -  call mom & dad (urgent!)"),
        (["visa", "--due", "2027-03-05 14:00"], "#1  -  Fri 5 Mar 2027 14:00  visa"),
    ],
)
def test_list_line_for_each_shape_of_task(add_args: list[str], line: str, run) -> None:
    run("add", *add_args)
    assert run("list").out == line + "\n"


def test_list_marks_a_task_overdue_once_its_time_has_come(
    run, capsys: pytest.CaptureFixture[str]
) -> None:
    run("add", "stand-up", "--due", "09:00")  # at 08:00: due today at 09:00
    capsys.readouterr()
    for hour, marked in ((8, False), (9, True), (10, True)):
        later = datetime(2026, 11, 24, hour, 0, tzinfo=UTC)
        assert cli.main(["list"], io.StringIO(), later, SETTINGS) == 0
        out = capsys.readouterr().out
        assert out.endswith("(overdue)  stand-up\n") is marked, (hour, out)


def test_list_changes_nothing(run) -> None:
    run("add", "a", "-p", "high", "--due", "+2h")
    run("add", "b")
    before = [dict(row) for row in stored()]
    first = run("list").out
    second = run("list").out
    assert first == second
    assert [dict(row) for row in stored()] == before


@pytest.mark.parametrize("extra", [["soon"], ["--all"], ["-p", "high"], ["1", "2"]])
def test_list_takes_no_arguments(extra: list[str], run) -> None:
    run("add", "buy milk")
    result = run("list", *extra)
    assert result.code == 2
    assert "usage" in result.err.lower()
    assert result.out == ""


def test_top_level_help_lists_the_list_command(run) -> None:
    assert "list" in run("--help").out


def test_list_help_exits_zero(run) -> None:
    result = run("list", "--help")
    assert result.code == 0
    assert "list" in result.out
