"""Gherkin steps specific to the task-priority feature."""

import sqlite3
from datetime import timedelta

from pytest_bdd import given, parsers, then, when

from support import crash_writer
from support.old_database import EARLIER_TITLES, build_version_1_database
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


@when(parsers.re(r"the upgrade is interrupted before it finishes$"))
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


@then(parsers.re(r"the confirmation line contains `\[high\]`$"))
def _then_shows_high(world: World) -> None:
    assert "[high]" in world.stdout


@then(parsers.re(r"the confirmation line does not contain a priority tag$"))
def _then_no_tag(world: World) -> None:
    assert "[" not in world.stdout


# --- Then: the upgrade -----------------------------------------------------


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
