"""Gherkin steps specific to the task-priority feature."""

import re
import sqlite3
from datetime import timedelta

from pytest_bdd import given, parsers, then, when

from qa_lib.old_database import EARLIER_TITLES, build_version_1_database
from support import crash_writer
from support.command_run import CommandRun
from support.world import World

PRIORITY_NUMBER = {"high": 1, "medium": 2, "low": 3}


def _only_task(world: World) -> dict[str, object]:
    (task,) = world.tasks()
    return task


def _schema_version(world: World) -> int:
    connection = sqlite3.connect(world.db_path)
    try:
        return int(connection.execute("PRAGMA user_version").fetchone()[0])
    finally:
        connection.close()


# --- Given / When ----------------------------------------------------------


@given(parsers.re(r"a task database created before priorities existed that contains two tasks$"))
def _given_old_database(world: World) -> None:
    build_version_1_database(world.db_path)


@when(
    parsers.re(
        r"`tq add call dentist -p high` is interrupted while it opens that database "
        r"for the first time$"
    )
)
def _when_upgrade_interrupted(world: World) -> None:
    crash_writer.kill_migration_midway()


# --- Then: the stored priority ---------------------------------------------


@then(
    parsers.re(
        r'a task titled "(?P<title>[^"]+)" is created with (?P<level>high|medium|low) priority$'
    )
)
def _then_titled_task_with_priority(world: World, title: str, level: str) -> None:
    task = _only_task(world)
    assert task["title"] == title
    assert task["priority"] == PRIORITY_NUMBER[level]


@then(parsers.re(r"the task is created with (?P<level>high|medium|low) priority$"))
def _then_task_with_priority(world: World, level: str) -> None:
    assert _only_task(world)["priority"] == PRIORITY_NUMBER[level]


@then(parsers.re(r"the task is created with high priority and a due time two hours from now$"))
def _then_high_priority_and_due(world: World) -> None:
    task = _only_task(world)
    assert task["priority"] == PRIORITY_NUMBER["high"]
    assert task["due_utc"] == int((world.now + timedelta(hours=2)).timestamp())


# --- Then: messages --------------------------------------------------------


@then(parsers.re(r"the command prints an error listing the accepted priority values$"))
def _then_lists_priorities(world: World) -> None:
    for value in ("high", "medium", "low"):
        assert value in world.stderr, f"{value!r} missing from: {world.stderr!r}"


@then(parsers.re(r"the command prints a usage error whose last line is `(?P<line>[^`]+)`$"))
def _then_usage_error_last_line(world: World, line: str) -> None:
    assert "usage" in world.stderr.lower(), world.stderr
    assert world.stderr.splitlines()[-1] == line, world.stderr


@then(parsers.re(r"each prints a usage error whose last line is `(?P<line>[^`]+)`$"))
def _then_each_usage_error_last(each_command: list[CommandRun], line: str) -> None:
    assert len(each_command) == 2, each_command
    for run in each_command:
        assert "usage" in run.stderr.lower(), run
        assert run.stderr.splitlines()[-1] == line, run


@then(parsers.re(r"the confirmation line contains `\[high\]`$"))
def _then_shows_high(world: World) -> None:
    assert "[high]" in world.stdout


@then(
    parsers.re(r"the confirmation line shows the new task's ID and the title `(?P<title>[^`]+)`$")
)
def _then_shows_id_and_title(world: World, title: str) -> None:
    task = _only_task(world)
    assert task["title"] == title
    assert re.search(rf"#{task['id']}\b.*{re.escape(title)}", world.stdout), world.stdout


@then(parsers.re(r"the confirmation line contains none of `\[high\]`, `\[medium\]` and `\[low\]`$"))
def _then_no_priority_tag(world: World) -> None:
    for tag in ("[high]", "[medium]", "[low]"):
        assert tag not in world.stdout, world.stdout


# --- Then: the upgrade -----------------------------------------------------


@then(
    parsers.re(
        r"`tq list` shows the two earlier tasks and `(?P<title>[^`]+)`, each with priority `-`$"
    )
)
def _then_list_shows_tasks_with_medium_priority(world: World, title: str) -> None:
    assert world.run(["list"]) == 0, world.stderr
    shown = {}
    for line in world.stdout.splitlines():
        match = re.match(r"#\d+\s{2,}(?P<priority>\S+)\s{2,}.+?\s{2,}(?P<title>.+)$", line)
        assert match, f"not a task line: {line!r}"
        shown[match["title"]] = match["priority"]
    for expected in (*EARLIER_TITLES, title):
        assert shown.get(expected) == "-", f"{expected!r} not shown with priority -: {shown!r}"


@then(parsers.re(r"the two earlier tasks are still stored, each with medium priority$"))
def _then_earlier_tasks_kept(world: World) -> None:
    earlier = [task for task in world.tasks() if task["title"] in EARLIER_TITLES]
    assert [task["title"] for task in earlier] == list(EARLIER_TITLES)
    assert [task["priority"] for task in earlier] == [PRIORITY_NUMBER["medium"]] * 2


@then(parsers.re(r"the new task is stored with high priority$"))
def _then_new_task_high(world: World) -> None:
    assert world.tasks()[-1]["title"] == "call dentist"
    assert world.tasks()[-1]["priority"] == PRIORITY_NUMBER["high"]


@then(parsers.re(r"the database is still usable$"))
def _then_still_usable(world: World) -> None:
    connection = sqlite3.connect(world.db_path)
    try:
        assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    finally:
        connection.close()
    assert _schema_version(world) == 1  # the interrupted upgrade left no trace
    assert [task["title"] for task in world.tasks()] == list(EARLIER_TITLES)


@then(parsers.re(r"a later `tq add` completes the upgrade$"))
def _then_later_add_upgrades(world: World) -> None:
    assert world.run(["add", "after the interruption"]) == 0, world.stderr
    assert _schema_version(world) == 2
    titles = [task["title"] for task in world.tasks()]
    assert titles == [*EARLIER_TITLES, "after the interruption"]
    assert {task["priority"] for task in world.tasks()} == {PRIORITY_NUMBER["medium"]}
