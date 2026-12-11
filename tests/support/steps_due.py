"""Gherkin steps for due times: setting the date, and checking what was understood."""

import re
from datetime import date, timedelta

from pytest_bdd import given, parsers, then

from support.command_run import CommandRun
from support.expectations import MONTHS, WEEKDAYS, expected_due
from support.world import World
from tq.domain.due import ACCEPTED_FORMS_HELP

_WEEKDAY_PATTERN = "|".join(WEEKDAYS)
_MONTH_PATTERN = "|".join(MONTHS)

OFFSETS = {
    "two hours": timedelta(hours=2),
    "ninety minutes": timedelta(minutes=90),
    "seven days": timedelta(days=7),
}


def _single_task(world: World) -> dict[str, object]:
    (task,) = world.tasks()
    return task


# --- Given: the clock ------------------------------------------------------


@given(
    parsers.re(
        r"the local time is (?P<hour>\d{2}):(?P<minute>\d{2}) "
        rf"on a (?P<weekday>{_WEEKDAY_PATTERN})$"
    )
)
def _given_time_on_a_weekday(world: World, hour: str, minute: str, weekday: str) -> None:
    # The scenario week is the one holding the default date, Tuesday 2026-11-24.
    monday = world.wall_clock.date() - timedelta(days=world.wall_clock.weekday())
    day = monday + timedelta(days=WEEKDAYS.index(weekday))
    world.wall_clock = world.wall_clock.replace(
        year=day.year, month=day.month, day=day.day, hour=int(hour), minute=int(minute)
    )


@given(
    parsers.re(
        rf"the local date is (?:(?P<weekday>{_WEEKDAY_PATTERN}) )?(?P<day>\d{{1,2}}) "
        rf"(?P<month>{_MONTH_PATTERN}) (?P<year>\d{{4}})"
        r"(?: and the time is (?P<hour>\d{2}):(?P<minute>\d{2}))?$"
    )
)
def _given_date(
    world: World,
    weekday: str | None,
    day: str,
    month: str,
    year: str,
    hour: str | None,
    minute: str | None,
) -> None:
    chosen = date(int(year), MONTHS.index(month) + 1, int(day))
    if weekday is not None:
        assert WEEKDAYS[chosen.weekday()] == weekday, f"{chosen} is not a {weekday}"
    world.wall_clock = world.wall_clock.replace(
        year=chosen.year, month=chosen.month, day=chosen.day
    )
    if hour is not None and minute is not None:
        world.wall_clock = world.wall_clock.replace(hour=int(hour), minute=int(minute))


@given(parsers.re(r"no task has been added yet$"))
def _given_no_task_yet(world: World) -> None:
    assert world.tasks() == []


# --- Then: the stored due time ---------------------------------------------


@then(parsers.re(r"the task is created with a due time of (?P<phrase>.+)$"))
def _then_due_time_of(world: World, phrase: str) -> None:
    expected = expected_due(phrase, world.wall_clock.date())
    assert _single_task(world)["due_utc"] == int(expected.timestamp())


@then(parsers.re(r"each creates a task with a due time of (?P<phrase>.+)$"))
def _then_each_creates_task_due(world: World, each_command: list[CommandRun], phrase: str) -> None:
    expected = int(expected_due(phrase, world.wall_clock.date()).timestamp())
    assert [run.code for run in each_command] == [0] * len(each_command), each_command
    assert [task["due_utc"] for task in world.tasks()] == [expected] * len(each_command)


@then(parsers.re(r"the command prints an error that contains `(?P<text>[^`]+)`$"))
def _then_error_contains(world: World, text: str) -> None:
    assert text in world.stderr, world.stderr


@then(parsers.re(r'a task titled "(?P<title>[^"]+)" is created with a due time of (?P<phrase>.+)$'))
def _then_titled_task_due_time_of(world: World, title: str, phrase: str) -> None:
    expected = expected_due(phrase, world.wall_clock.date())
    task = _single_task(world)
    assert task["title"] == title
    assert task["due_utc"] == int(expected.timestamp())


@then(
    parsers.re(
        r"the task is created with a due time (?P<amount>two hours|ninety minutes|seven days) "
        r"after the current time$"
    )
)
def _then_due_offset_after_now(world: World, amount: str) -> None:
    assert _single_task(world)["due_utc"] == int((world.now + OFFSETS[amount]).timestamp())


@then(
    parsers.re(
        r'a task titled "(?P<title>[^"]+)" is created with a due time one hour after the '
        r"current time$"
    )
)
def _then_titled_due_one_hour_after_now(world: World, title: str) -> None:
    task = _single_task(world)
    assert task["title"] == title
    assert task["due_utc"] == int((world.now + timedelta(hours=1)).timestamp())


# --- Then: messages ---------------------------------------------------------


@then(parsers.re(r"the command prints `(?P<line>[^`]+)` and exits with status (?P<code>[1-9]\d*)$"))
def _then_prints_error_and_exits(world: World, line: str, code: str) -> None:
    lines = world.stderr.strip().splitlines()
    assert lines[-1] == line, world.stderr
    # Only purge asks before it fails: its table and question come first.
    before = lines[:-1]
    if before:
        assert before[-1].rstrip().endswith("for good? [y/N]"), world.stderr
    assert world.exit_code == int(code)


@then(parsers.re(r"the command reports `(?P<line>[^`]+)`$"))
def _then_reports_error_line(world: World, line: str) -> None:
    assert world.stderr.strip() == line


@then(parsers.re(r"the command exits with status (?P<code>[1-9]\d*)$"))
@then(parsers.re(r"exits with status (?P<code>[1-9]\d*)$"))
def _then_exits_with_status(world: World, code: str) -> None:
    assert world.exit_code == int(code)


@then(
    parsers.re(
        r"the command prints an error listing the accepted forms that ends with "
        r"`(?P<tail>[^`]+)`$"
    )
)
def _then_formats_then_tail(world: World, tail: str) -> None:
    assert ACCEPTED_FORMS_HELP in world.stderr, world.stderr
    assert world.stderr.strip().endswith(tail), world.stderr


@then(
    parsers.re(
        r"each prints an error that starts `(?P<start>[^`]*<value>[^`]*)`, with `<value>` being "
        r"(?P<values>.+) respectively, and lists the accepted forms$"
    )
)
def _then_each_error_starts_and_lists_formats(
    each_command: list[CommandRun], start: str, values: str
) -> None:
    expected = re.findall(r"`([^`]+)`", values)
    assert len(expected) == len(each_command)
    for run, value in zip(each_command, expected, strict=True):
        assert run.stderr.startswith(start.replace("<value>", value) + " "), run
        assert ACCEPTED_FORMS_HELP in run.stderr, run
        assert run.stdout == "", run


@then(
    parsers.re(
        r"the command prints an error that starts `(?P<start>[^`]+)` and lists the accepted "
        r"forms$"
    )
)
def _then_error_starts_and_lists_formats(world: World, start: str) -> None:
    assert world.stderr.startswith(start + " "), world.stderr
    assert ACCEPTED_FORMS_HELP in world.stderr, world.stderr


@then(parsers.re(r"the command prints an error that starts `(?P<start>[^`]+)`$"))
def _then_error_starts(world: World, start: str) -> None:
    assert world.stderr.startswith(start), world.stderr


@then(
    parsers.re(
        r"the command prints an error that starts `(?P<start>[^`]+)` and names the form "
        r"`(?P<form>[^`]+)`$"
    )
)
def _then_error_starts_and_names_form(world: World, start: str, form: str) -> None:
    assert world.stderr.startswith(start + " "), world.stderr
    assert form in world.stderr, world.stderr


@then(
    parsers.re(
        r"the command prints an error that ends with `(?P<tail>[^`]+)` and exits with status "
        r"(?P<code>[1-9]\d*)$"
    )
)
def _then_error_ends_with(world: World, tail: str, code: str) -> None:
    assert world.stderr.strip().endswith(tail), world.stderr
    assert world.exit_code == int(code), world.stderr


@then(parsers.re(r"standard error starts with `(?P<start>[^`]+)`$"))
def _then_stderr_starts_with(world: World, start: str) -> None:
    assert world.stderr.startswith(start), world.stderr


@then(parsers.re(r"the first line of standard error is the line `(?P<line>[^`]+)`$"))
def _then_stderr_first_line_is(world: World, line: str) -> None:
    lines = world.stderr.splitlines()
    assert lines, world.stderr
    assert lines[0] == line, world.stderr


@then(parsers.re(r"the second line of standard error starts with `(?P<start>[^`]+)`$"))
def _then_stderr_second_line_starts_with(world: World, start: str) -> None:
    lines = world.stderr.splitlines()
    assert len(lines) >= 2, world.stderr
    assert lines[1].startswith(start), world.stderr


@then(
    parsers.re(
        r"the command prints a usage error naming `(?P<word>[^`]+)` whose last line is "
        r"`(?P<line>[^`]+)`$"
    )
)
def _then_usage_error_naming_word_ending_in(world: World, word: str, line: str) -> None:
    assert world.stderr.startswith("usage: tq when"), world.stderr
    lines = world.stderr.splitlines()
    assert word in "\n".join(lines[:-1]), world.stderr
    assert lines[-1] == line, world.stderr


@then(
    parsers.re(
        r"the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with "
        r"status 1$"
    )
)
def _then_suggests_unambiguous_forms(world: World) -> None:
    assert "YYYY-MM-DD" in world.stderr
    assert "month name" in world.stderr
    assert world.exit_code == 1, world.stderr


@then(
    parsers.re(
        r"the command prints an error mentioning the `--` separator and exits with status 1$"
    )
)
def _then_mentions_separator(world: World) -> None:
    assert re.search(r"(?<![\w-])--(?![\w-])", world.stderr), world.stderr
    assert world.exit_code == 1, world.stderr


@then(parsers.re(r"the confirmation line shows the due time as `(?P<shown>[^`]+)`$"))
def _then_confirmation_shows(world: World, shown: str) -> None:
    assert shown in world.stdout, world.stdout


@then(parsers.re(r"the command prints `(?P<shown>[^`]+)` and exits with status 0$"))
def _then_prints_and_succeeds(world: World, shown: str) -> None:
    assert world.exit_code == 0, world.stderr
    assert world.stdout.strip() == shown


@then(parsers.re(r"the command prints the same ambiguity error that `(?P<command>[^`]+)` prints$"))
def _then_same_error_as(world: World, command: str) -> None:
    mine = (world.exit_code, world.stdout, world.stderr)
    world.run_command_line(command)
    theirs = (world.exit_code, world.stdout, world.stderr)
    world.exit_code, world.stdout, world.stderr = mine  # later steps judge the first command
    assert theirs[2] == mine[2]
    assert "month name" in mine[2]
