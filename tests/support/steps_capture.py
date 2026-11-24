"""Gherkin steps specific to the task-capture feature."""

import re
import sqlite3
import threading
from datetime import date, datetime, time, timedelta

from pytest_bdd import parsers, then, when

from support import crash_writer
from support.steps_common import local_epoch
from support.world import World

# --- When ------------------------------------------------------------------


@when(parsers.re(r"the user adds two tasks one after the other$"))
def _when_two_tasks_in_a_row(world: World) -> None:
    world.run(["add", "first task"])
    world.run(["add", "second task"])


@when(parsers.re(r"two `tq add` commands run at the same moment$"))
def _when_two_run_together(world: World) -> None:
    barrier = threading.Barrier(2)
    errors: list[BaseException] = []

    def add(title: str) -> None:
        try:
            barrier.wait()
            world.run(["add", title])
        except BaseException as error:  # re-raised below, in the step's own thread
            errors.append(error)

    threads = [threading.Thread(target=add, args=(f"task {n}",)) for n in (1, 2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    if errors:
        raise errors[0]


@when(parsers.re(r"`tq add` is interrupted before it prints its confirmation$"))
def _when_interrupted(world: World) -> None:
    crash_writer.kill_writer_mid_transaction()


# --- Then: what was stored -------------------------------------------------


@then(parsers.re(r'a task titled "(?P<title>[^"]+)" is created$'))
def _then_task_created(world: World, title: str) -> None:
    assert [row["title"] for row in world.tasks()] == [title]


@then(parsers.re(r"no task is created$"))
def _then_no_task(world: World) -> None:
    assert world.tasks() == []


@then(parsers.re(r"the task is created with no due time$"))
def _then_no_due(world: World) -> None:
    (task,) = world.tasks()
    assert task["due_utc"] is None


@then(
    parsers.re(
        r"the task is created with a due time of "
        r"(?P<day>\d{4}-\d{2}-\d{2}) (?P<hour>\d{2}):(?P<minute>\d{2}) local time$"
    )
)
def _then_due_absolute(world: World, day: str, hour: str, minute: str) -> None:
    expected = datetime.fromisoformat(day).replace(hour=int(hour), minute=int(minute))
    (task,) = world.tasks()
    assert task["due_utc"] == local_epoch(expected)


@then(parsers.re(r"the task is created with a due time two hours after the current time$"))
def _then_due_in_two_hours(world: World) -> None:
    (task,) = world.tasks()
    assert task["due_utc"] == int((world.now + timedelta(hours=2)).timestamp())


@then(
    parsers.re(
        r"the task is created with a due time of (?P<day>today|tomorrow) at "
        r"(?P<hour>\d{2}):(?P<minute>\d{2})$"
    )
)
def _then_due_named_day(world: World, day: str, hour: str, minute: str) -> None:
    base: date = world.wall_clock.date() + timedelta(days=1 if day == "tomorrow" else 0)
    expected = datetime.combine(base, time(int(hour), int(minute)))
    (task,) = world.tasks()
    assert task["due_utc"] == local_epoch(expected)


# --- Then: what was printed ------------------------------------------------


@then(parsers.re(r"the command prints the new task's ID and title$"))
def _then_prints_id_and_title(world: World) -> None:
    (task,) = world.tasks()
    pattern = rf"#{task['id']}\b.*{re.escape(str(task['title']))}"
    assert re.search(pattern, world.stdout), world.stdout


@then(parsers.re(r"the confirmation shows no due time$"))
def _then_confirmation_no_due(world: World) -> None:
    assert "due" not in world.stdout.lower()


@then(parsers.re(r"the confirmation shows that due time in local time$"))
def _then_confirmation_shows_due(world: World) -> None:
    assert "2026-11-25 09:00" in world.stdout, world.stdout


@then(parsers.re(r"the confirmation shows the due time in the local time zone$"))
def _then_confirmation_local_zone(world: World) -> None:
    # The scenario sets the zone to UTC+03:00; 09:00 local is 06:00 UTC.
    assert "2026-11-25 09:00" in world.stdout, world.stdout
    assert "06:00" not in world.stdout


# --- Then: IDs and durability ----------------------------------------------


@then(parsers.re(r"the first is assigned an ID and the second is assigned a strictly larger ID$"))
def _then_ids_increase(world: World) -> None:
    first, second = world.tasks()
    assert isinstance(first["id"], int)
    assert isinstance(second["id"], int)
    assert first["id"] < second["id"]


@then(parsers.re(r"both tasks are stored with different IDs$"))
def _then_two_distinct_ids(world: World) -> None:
    ids = [task["id"] for task in world.tasks()]
    assert len(ids) == 2
    assert len(set(ids)) == 2


@then(parsers.re(r"neither command fails because of the other$"))
def _then_neither_failed(world: World) -> None:
    assert world.exit_codes == [0, 0]


@then(parsers.re(r"storage contains either the complete new task or no new task$"))
def _then_complete_or_nothing(world: World) -> None:
    if world.db_path.exists():
        connection = sqlite3.connect(world.db_path)
        try:
            assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        finally:
            connection.close()
    tasks = world.tasks()
    assert len(tasks) <= 1
    for task in tasks:
        assert str(task["title"]).strip()
        assert task["created_utc"] is not None


@then(parsers.re(r"later `tq add` commands still work$"))
def _then_later_adds_work(world: World) -> None:
    assert world.run(["add", "after the crash"]) == 0
    assert "after the crash" in [task["title"] for task in world.tasks()]


@then(parsers.re(r"the data location is created and the task is stored$"))
def _then_data_location_created(world: World) -> None:
    assert world.db_path.exists()
    assert [task["title"] for task in world.tasks()] == ["first task"]
