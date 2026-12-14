"""Tests of the command line layer: arguments, prompting, printing and exit codes."""

import io
import json
import os
import re
import sqlite3
import stat
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import pytest

from support.cli_runner import NOW, SETTINGS
from tq import cli
from tq.render.hints import TITLE_FIRST_HINT
from tq.storage import configuration
from tq.storage.environment import Environment
from tq.storage.paths import database_path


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


@pytest.mark.parametrize("typed", ["\n", "   \n", ""])
def test_an_empty_answer_at_the_prompt_is_an_error_naming_the_missing_title(
    typed: str,
    run,
) -> None:
    result = run("add", stdin=typed)
    assert result.code == 1
    # The prompt is on standard error; a piped answer ends its line (design D1).
    assert result.err == "Title: \ntq: A title is required.\n"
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
    assert result.out == ""
    # Only the Title prompt, with its line ended by the piped answer, may come first.
    err = result.err.removeprefix("Title: \n") if argv == ["add", "--due", "+1h"] else result.err
    assert len(err.splitlines()) == 1
    assert err.startswith("tq: ")
    assert fragment in err
    assert stored() == []


# --- usage errors and help -------------------------------------------------


def test_unknown_command_exits_two_and_names_it(run) -> None:
    result = run("remove", "3")
    assert result.code == 2
    assert "remove" in result.err


def test_version_followed_by_two_words_names_the_first(run) -> None:
    result = run("--version", "x", "y")
    assert result.code == 2
    assert result.err == "tq: unexpected 'x' after --version. Try 'tq --version'.\n"


@pytest.mark.skipif(os.geteuid() == 0, reason="root may enter any folder")
def test_add_refuses_a_data_location_that_cannot_be_entered_before_the_prompt(
    run, data_home: Path
) -> None:
    folder = data_home / SETTINGS.data_directory
    folder.mkdir(parents=True)
    folder.chmod(0)
    try:
        result = run("add", stdin="")
        assert result.code == 1
        assert result.err.startswith("tq: Cannot open the data location")
        assert "Title:" not in result.err
    finally:
        folder.chmod(stat.S_IRWXU)
    assert list(folder.iterdir()) == []


def test_help_lists_the_add_command_and_exits_zero(run) -> None:
    result = run("--help")
    assert result.code == 0
    assert "add" in result.out


def test_top_help_lines_up_every_command_description_in_one_column(run) -> None:
    lines = run("--help").out.split("commands:\n", 1)[1].splitlines()
    command_lines = [line for line in lines if line.startswith("  ") and line[2:3].strip()]
    assert len(command_lines) >= 10
    starts = {line: re.match(r"  \S+ +", line).end() for line in command_lines}
    assert len(set(starts.values())) == 1, command_lines


def flat(text: str) -> str:
    return " ".join(text.split())


def test_the_by_id_due_help_says_all_following_words_are_read(run) -> None:
    reschedule = flat(run("1", "--help").out)
    assert "all following words up to the next option are read" in reschedule
    assert "or none to remove the due time" in reschedule
    duplicate = flat(run("dup", "--help").out)
    assert "all following words up to the next option are read" in duplicate
    assert "or none for no due time" in duplicate


def test_dup_help_describes_its_id_as_reschedule_help_does(run) -> None:
    phrase = "as '3' or '#3' (the second needs quotes in most shells)"
    assert phrase in flat(run("1", "--help").out)
    assert "the task to copy, " + phrase in flat(run("dup", "--help").out)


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


def test_add_help_describes_the_priority_option(run) -> None:
    result = run("add", "--help")
    assert "--priority" in result.out
    assert "high" in result.out


# --- flexible due input: several words, the separator, the preview ----------

WEDNESDAY_9AM = int(datetime(2026, 11, 25, 9, 0, tzinfo=UTC).timestamp())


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


def test_a_closed_output_pipe_is_traced_as_141_without_an_error_and_raised_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rules out: a pipe closed by the reader traced as exit 1 with a crash, or swallowed."""
    trace = tmp_path / "pipe.jsonl"
    monkeypatch.setenv(SETTINGS.trace_variable, str(trace))

    class GoneReader(io.StringIO):
        def write(self, text: str, /) -> int:
            raise BrokenPipeError

    monkeypatch.setattr(sys, "stdout", GoneReader())
    with pytest.raises(BrokenPipeError):
        cli.main(["--version"], io.StringIO(""), NOW, SETTINGS)
    (line,) = [json.loads(text) for text in trace.read_text(encoding="utf-8").splitlines()]
    assert line["event"] == "exit"
    assert line["exit"] == 141
    assert "error" not in line
