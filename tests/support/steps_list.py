"""Gherkin steps for the task-list feature: setup through real commands, checks on the output."""

import re
from datetime import timedelta

from pytest_bdd import given, parsers, then, when

from support.world import World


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
    assert line in _lines(world), f"{line!r} not in {_lines(world)!r}"


@then(parsers.re(r"the command prints `(?P<text>[^`]+)`$"))
def _then_prints_text(world: World, text: str) -> None:
    assert world.stdout.strip() == text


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
