"""Gherkin steps specific to the task-capture feature."""

import os
import re
import shlex
import sqlite3
import threading
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, then, when

from support import crash_writer
from support.command_run import CommandRun
from support.world import World

# --- Given: where the data location is ---------------------------------------


def _isolate_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Make ``HOME`` a fresh folder and the current folder another one, so the real data is safe.

    Fails the test when ``HOME`` is not under the test's temporary folder.
    """
    home = tmp_path / "home"
    work = tmp_path / "work"
    home.mkdir()
    work.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(work)
    assert Path(os.environ["HOME"]).resolve().is_relative_to(tmp_path.resolve())
    assert Path.home().resolve().is_relative_to(tmp_path.resolve())
    assert Path.cwd().resolve().is_relative_to(tmp_path.resolve())


@given(parsers.re(r"`XDG_DATA_HOME` is set to an absolute path of an empty folder$"))
def _given_xdg_empty_folder(world: World) -> None:
    world.data_home.mkdir(parents=True)
    assert Path(os.environ["XDG_DATA_HOME"]) == world.data_home
    assert list(world.data_home.iterdir()) == []


@given(parsers.re(r"`XDG_DATA_HOME` is not set$"))
def _given_xdg_unset(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _isolate_home(monkeypatch, tmp_path)
    monkeypatch.delenv("XDG_DATA_HOME")


@given(parsers.re(r"`XDG_DATA_HOME` is set to the empty value$"))
def _given_xdg_empty(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _isolate_home(monkeypatch, tmp_path)
    monkeypatch.setenv("XDG_DATA_HOME", "")


@given(parsers.re(r"`XDG_DATA_HOME` is set to the relative path `(?P<path>[^`]+)`$"))
def _given_xdg_relative(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, path: str) -> None:
    _isolate_home(monkeypatch, tmp_path)
    assert not Path(path).is_absolute()
    monkeypatch.setenv("XDG_DATA_HOME", path)


@given(parsers.re(r"the home folder holds no `\.local` folder$"))
def _given_home_without_local() -> None:
    assert not (Path(os.environ["HOME"]) / ".local").exists()


@given(parsers.re(r"the task database file exists and is empty$"))
def _given_empty_database_file(world: World) -> None:
    world.db_path.parent.mkdir(parents=True)
    world.db_path.touch()
    assert world.db_path.stat().st_size == 0


# --- Then: where the data went ------------------------------------------------


@then(parsers.re(r"the file `tq/tq\.db` exists in that folder$"))
def _then_file_in_xdg_folder(world: World) -> None:
    assert (world.data_home / "tq" / "tq.db").is_file()


@then(parsers.re(r"the file `\.local/share/tq/tq\.db` exists in the home folder$"))
def _then_file_in_home(tmp_path: Path) -> None:
    home = Path(os.environ["HOME"])
    assert home.resolve().is_relative_to(tmp_path.resolve())
    assert (home / ".local" / "share" / "tq" / "tq.db").is_file()


@then(parsers.re(r"no folder `(?P<name>[^`]+)` is created in the current folder$"))
def _then_no_folder_in_cwd(name: str) -> None:
    assert not (Path.cwd() / name).exists()
    assert list(Path.cwd().iterdir()) == []


# --- When ------------------------------------------------------------------


@when(
    parsers.re(
        r"the user runs each of "
        r"(?P<commands>`tq add [^`]+`(?:, `tq add [^`]+`)* and `tq add [^`]+`)$"
    ),
    target_fixture="each_command",
)
def _when_user_runs_each(world: World, commands: str) -> list[CommandRun]:
    """Run every quoted `tq add` command in turn; keep its words, exit code and both streams."""
    runs: list[CommandRun] = []
    for command in re.findall(r"`(tq [^`]+)`", commands):
        words = shlex.split(command)
        code = world.run(words[1:])
        runs.append(CommandRun(words, code, world.stdout, world.stderr))
    return runs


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


@then(
    parsers.re(
        r"each prints a usage error with the line `(?P<template>[^`]+)`, with `<word>` the "
        r"attached form, followed by the last line `(?P<last>[^`]+)`, and exits with status 2$"
    )
)
def _then_each_usage_error_lines(each_command: list[CommandRun], template: str, last: str) -> None:
    assert len(each_command) >= 2, each_command
    for run in each_command:
        lines = run.stderr.splitlines()
        assert run.code == 2, run
        assert "usage" in run.stderr.lower(), run
        assert lines[-2] == template.replace("<word>", run.words[-1]), run
        assert lines[-1] == last, run


@then(parsers.re(r"the task is created with no due time$"))
def _then_no_due(world: World) -> None:
    (task,) = world.tasks()
    assert task["due_utc"] is None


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
    assert "Wed 25 Nov 09:00" in world.stdout, world.stdout


@then(parsers.re(r"the confirmation shows the due time in the local time zone$"))
def _then_confirmation_local_zone(world: World) -> None:
    # The scenario sets the zone to UTC+03:00; 09:00 local is 06:00 UTC.
    assert "Wed 25 Nov 09:00" in world.stdout, world.stdout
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
