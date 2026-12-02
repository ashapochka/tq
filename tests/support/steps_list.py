"""Gherkin steps for the task-list feature: setup through real commands, checks on the output."""

from __future__ import annotations

import re
from datetime import timedelta
from typing import TYPE_CHECKING

from pytest_bdd import given, parsers, then, when

from support.world import World
from support.write_lock import take_write_lock

if TYPE_CHECKING:  # steps_failures loads after this module, so it is not imported at run time
    from support.steps_failures import Surroundings


@given(
    parsers.re(
        r"another program holds a write lock on the task database, has written a task "
        r'"(?P<title>[^"]+)" that it has not yet saved, and keeps the lock for longer than '
        r"five seconds$"
    )
)
def _given_lock_with_unsaved_task(world: World, surroundings: Surroundings, title: str) -> None:
    lock = take_write_lock(world)
    surroundings.lock = lock
    lock.execute("INSERT INTO tasks (title, created_utc) VALUES (?, 0)", (title,))


@when(parsers.re(r"the user runs `(?P<command>[^`]+)` while the lock is still held$"))
def _when_run_while_locked(world: World, command: str) -> None:
    world.run_command_line(command)


@then(
    parsers.re(r'the command prints the line `(?P<line>[^`]+)` and no line with "(?P<word>[^"]+)"$')
)
def _then_line_and_no_word(world: World, line: str, word: str) -> None:
    assert world.stderr == ""
    assert line in _lines(world), f"{line!r} not in {_lines(world)!r}"
    assert not any(word in other for other in _lines(world))


@then(parsers.re(r'the command prints one task line, for task (?P<number>\d+) "(?P<title>[^"]+)"$'))
def _then_one_task_line(world: World, number: str, title: str) -> None:
    (line,) = _lines(world)
    assert line.startswith(f"#{number}  ")
    assert line.endswith(f"  {title}")


@then(
    parsers.re(r"(?:the command )?exits with status (?P<status>\d+) before the lock is released$")
)
def _then_exit_while_locked(world: World, surroundings: Surroundings, status: str) -> None:
    assert surroundings.lock is not None, "the lock was released before the command ended"
    assert world.exit_code == int(status), world.stderr


def _lines(world: World) -> list[str]:
    return world.stdout.splitlines()


def _titles_in_listed_order(world: World) -> list[str]:
    """Map each ``#<id>`` at the start of an output line to the title stored under that id."""
    title_by_id = {task["id"]: task["title"] for task in world.tasks()}
    titles = []
    for line in _lines(world):
        match = re.match(r"#(\d+)\s", line)
        assert match, f"not a task line: {line!r}"
        titles.append(title_by_id[int(match.group(1))])
    return titles


# --- Given: setup through the real commands ---------------------------------


@given(parsers.re(r"the user has added `(?P<command>[^`]+)`$"))
def _given_added_by_command(world: World, command: str) -> None:
    assert world.run_command_line(command) == 0, world.stderr


@given(parsers.re(r'the user has added the task titled "(?P<title>[^"]+)"$'))
def _given_added_with_title(world: World, title: str) -> None:
    assert world.run(["add", title]) == 0, world.stderr


@given(parsers.re(r"the local time is now (?P<hour>\d{2}):(?P<minute>\d{2})$"))
def _given_time_moves_to(world: World, hour: str, minute: str) -> None:
    world.wall_clock = world.wall_clock.replace(hour=int(hour), minute=int(minute))


@given(parsers.re(r"the local time is now a week later$"))
def _given_a_week_later(world: World) -> None:
    world.wall_clock = world.wall_clock + timedelta(days=7)


# --- When -------------------------------------------------------------------


@when(parsers.re(r"the user runs `(?P<command>[^`]+)` twice$"))
def _when_run_twice(world: World, command: str) -> None:
    world.tasks_before = world.tasks()
    world.run_command_line(command)
    world.run_command_line(command)


# --- Then: what was printed -------------------------------------------------


@then(parsers.re(r"the command prints the line `(?P<line>[^`]+)`$"))
def _then_prints_line(world: World, line: str) -> None:
    shown = _lines(world)
    if "for good? [y/N]" in world.stderr:  # purge's list is part of its question, on stderr
        shown += world.stderr.splitlines()
    assert line in shown, f"{line!r} not in {shown!r}"


@then(parsers.re(r"the command prints `(?P<text>[^`]+)`$"))
def _then_prints_text(world: World, text: str) -> None:
    shown = world.stdout if world.exit_code == 0 else world.stderr
    assert shown.strip() == text


@then(parsers.re(r"the tasks are listed in the order (?P<titles>.+)$"))
def _then_order(world: World, titles: str) -> None:
    expected = re.findall(r'"([^"]+)"', titles)
    assert _titles_in_listed_order(world) == expected


@then(parsers.re(r"the due column of the task reads `(?P<text>[^`]+)`$"))
def _then_due_reads(world: World, text: str) -> None:
    (line,) = _lines(world)
    assert f"  {text}  " in line, line


@then(parsers.re(r"the due column of the task ends with `(?P<text>[^`]+)`$"))
def _then_due_ends_with(world: World, text: str) -> None:
    (line,) = _lines(world)
    assert f"{text}  " in line, line  # the marker is followed by the two spaces before the title


@then(parsers.re(r"the output does not contain `(?P<text>[^`]+)`$"))
def _then_absent(world: World, text: str) -> None:
    assert text not in world.stdout


@then(parsers.re(r"every title starts in the same column$"))
def _then_titles_aligned(world: World) -> None:
    titles = _titles_in_listed_order(world)
    starts = {len(line) - len(title) for line, title in zip(_lines(world), titles, strict=True)}
    assert len(starts) == 1, f"titles start in columns {sorted(starts)}"


@then(parsers.re(r"no line ends with a space$"))
def _then_no_trailing_space(world: World) -> None:
    assert not any(line != line.rstrip() for line in _lines(world))


# --- Then: nothing changes, and the refusal ----------------------------------


@then(parsers.re(r"both runs print the same output$"))
def _then_same_output(world: World) -> None:
    first, second = world.outputs[-2:]
    assert first == second
    assert first.strip()


@then(parsers.re(r"the stored task is unchanged$"))
def _then_unchanged(world: World) -> None:
    assert world.tasks() == world.tasks_before


@then(parsers.re(r"the command prints a usage error and exits with a non-zero status$"))
def _then_usage_error(world: World) -> None:
    assert world.exit_code not in (None, 0)
    assert "usage" in world.stderr.lower()


@then(parsers.re(r"the command does not print the task list$"))
def _then_no_list(world: World) -> None:
    assert world.stdout == ""
