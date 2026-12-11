"""Gherkin steps specific to the task-capture feature."""

import os
import re
import shlex
import threading
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from pytest_bdd import given, parsers, then, when

from support import crash_writer
from support.command_run import CommandRun
from support.world import World

if TYPE_CHECKING:  # steps_failures loads after this module, so it is not imported at run time
    from support.steps_failures import Surroundings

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


@when(parsers.re(r"two `tq add` commands run at the same moment in different terminals$"))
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


@given(parsers.re(r'one task "(?P<title>[^"]+)" is stored$'))
@given(parsers.re(r'the data location holds a task database with the task "(?P<title>[^"]+)"$'))
@given(parsers.re(r'the user has added the task titled "(?P<title>[^"]+)"$'))
def _given_one_task_stored(world: World, title: str) -> None:
    assert world.run(["add", title]) == 0, world.stderr


@when(
    parsers.re(
        r"`tq add (?P<title>\w+)` is killed while it writes the task, before it has finished$"
    )
)
def _when_killed_while_writing(world: World, title: str) -> None:
    crash_writer.kill_writer_mid_transaction(title)


# --- Then: what was stored -------------------------------------------------


@then(parsers.re(r'a task titled "(?P<title>[^"]+)" is created$'))
def _then_task_created(world: World, title: str) -> None:
    assert [row["title"] for row in world.tasks()] == [title]


@when(parsers.re(r"the user runs `tq add` with no title words and types `(?P<text>[^`]+)`$"))
def _when_no_title_words_and_types(world: World, text: str) -> None:
    world.run(["add"], stdin_text=text + "\n")


@then(parsers.re(r"the command prints the `Title:` prompt$"))
def _then_prints_prompt(world: World) -> None:
    assert world.stderr.startswith("Title: "), world.stderr


@then(
    parsers.re(
        r"then prints one line starting `tq: ` that names the file, says it is not a "
        r"tq task database, and suggests moving it aside to start a new one$"
    )
)
def _then_prompt_then_not_a_database(world: World) -> None:
    lines = [line for line in world.stderr.removeprefix("Title: ").splitlines() if line]
    assert len(lines) == 1, world.stderr
    assert lines[0].startswith("tq: "), lines[0]
    assert str(world.db_path) in lines[0], lines[0]
    assert re.search(r"not a tq task database", lines[0], re.IGNORECASE), lines[0]
    assert re.search(r"move it aside", lines[0], re.IGNORECASE), lines[0]


@then(parsers.re(r"no task is created$"))
def _then_no_task(world: World, surroundings: "Surroundings") -> None:
    """Restore the permissions first, then read the database: it cannot be read without them."""
    surroundings.restore_permissions()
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


@then(
    parsers.re(
        r"`tq list` prints either only the line `(?P<only>[^`]+)`, or that line and the line "
        r"`(?P<both>[^`]+)`$"
    )
)
def _then_list_is_one_or_two_lines(world: World, only: str, both: str) -> None:
    assert world.run(["list"]) == 0, world.stderr
    lines = world.stdout.splitlines()
    assert lines in ([only], [only, both]), lines


@then(
    parsers.re(
        r"a following `tq add third` prints a line starting `(?P<start>[^`]+)` and exits with "
        r"status 0$"
    )
)
def _then_following_add_works(world: World, start: str) -> None:
    assert world.run(["add", "third"]) == 0, world.stderr
    assert any(line.startswith(start) for line in world.stdout.splitlines()), world.stdout


@then(parsers.re(r"the data location is created and the task is stored$"))
def _then_data_location_created(world: World) -> None:
    assert world.db_path.exists()
    assert [task["title"] for task in world.tasks()] == ["first task"]
