"""Presentation helpers: pure functions that turn tasks and times into text for the screen.

Nothing here reads input or prints. The functions return strings and ``cli`` does
the printing, which keeps the wording easy to test on its own. This module may use
the domain but nothing else of ours (an architecture test checks that).
"""

from collections.abc import Sequence
from datetime import datetime

from tq.domain.priority import DEFAULT_PRIORITY
from tq.domain.task import Outcome, Task
from tq.domain.views import View

NO_TASKS = "No tasks."
"""What the active list says when there is no active task."""

NO_DONE_TASKS = "No done tasks."
"""What the done view says when there are none."""

NOTHING_IN_BIN = "Nothing in the bin."
"""What the bin view says when it is empty."""

_EMPTY = {View.ACTIVE: NO_TASKS, View.DONE: NO_DONE_TASKS, View.BIN: NOTHING_IN_BIN}

_COLUMN_GAP = "  "
_NOTHING = "-"  # shown for medium priority and for a missing due time


TITLE_FIRST_HINT = "If the rest is your title, put the title first, or write -- after the due time."
"""The advice ``add`` gives when ``--due`` swallowed title words."""


def format_give_a_time(example: str) -> str:
    """Write the hint that follows "Today at 09:00 has already passed.", ending with ``example``."""
    return f"Give a time, for example: {example}."


def format_dash_title_hint(program: str, word: str) -> str:
    """The line after a usage error for ``add``, for a title word that looks like an option."""
    return f"{program} add: if '{word}' is part of the title, write -- before the title words."


def format_unknown_time_zone(program: str, value: str) -> str:
    """The warning that ``TZ`` names no known time zone, so times are read and shown in UTC."""
    return (
        f"{program}: warning: TZ is '{value}', which is not a known time zone; "
        "times are read and shown in UTC."
    )


def format_version(program: str, version: str) -> str:
    """The ``--version`` line: the program name and its configured version."""
    return f"{program} {version}"


def format_unreadable_configuration(program: str, package: str, error: str) -> str:
    """The one line for a configuration file that cannot be used, ending with a reinstall hint.

    Args:
        program: The name the user ran, which starts the line.
        package: The name of the package to reinstall.
        error: The message of the configuration error.
    """
    return f"{program}: {error}. Reinstall {package}."


def format_task_in_bin(program: str, ids: Sequence[int]) -> str:
    """The refusal of ``done`` and ``undo`` for tasks in the bin, with the restoring command."""
    return ". ".join(
        f"Task #{task_id} is in the bin; restore it first with: {program} restore {task_id}"
        for task_id in ids
    )


def format_due(due: datetime, now: datetime) -> str:
    """Write a moment in local time as weekday, day, month, [year,] time: ``Fri 27 Nov 17:00``.

    The year is shown only when it is not the current year.

    Args:
        due: The moment to write. Must be timezone-aware.
        now: The current time, used to decide whether the year is the current one.
            Must be timezone-aware.

    Returns:
        The text, in the local (system) time zone.
    """
    local = due.astimezone()
    year = f" {local.year}" if local.year != now.astimezone().year else ""
    return f"{local:%a} {local.day} {local:%b}{year} {local:%H:%M}"


def format_confirmation(task: Task, now: datetime) -> str:
    """Describe a newly stored task in one line.

    The line has the ID and title, then the priority if it is not the default,
    then the local due time if there is one.

    Args:
        task: The stored task.
        now: The current time, passed on to ``format_due``.

    Returns:
        The line, for example ``added #1  call dentist  [high]  (due Wed 25 Nov 09:00)``.
    """
    line = f"added #{task.id}  {task.title}"
    if task.priority != DEFAULT_PRIORITY:
        line += f"  [{task.priority.label}]"
    if task.due is not None:
        line += f"  (due {format_due(task.due, now)})"
    return line


def format_done(outcome: Outcome) -> str:
    """Describe the result of marking one task done, or that it already was."""
    task = outcome.task
    return f"done #{task.id}  {task.title}" if outcome.changed else f"#{task.id} is already done"


def format_undone(outcome: Outcome) -> str:
    """Describe the result of putting one done task back on the list, or that it was not done."""
    task = outcome.task
    return f"undone #{task.id}  {task.title}" if outcome.changed else f"#{task.id} is not done"


def format_removed(program: str, outcome: Outcome) -> str:
    """Describe the result of moving one task to the bin, with how to undo it."""
    task = outcome.task
    if not outcome.changed:
        return f"#{task.id} is already in the bin"
    return f"removed #{task.id}  {task.title}  (restore with: {program} restore {task.id})"


def format_restored(outcome: Outcome) -> str:
    """Describe the result of taking one task out of the bin, or that it was not there."""
    task = outcome.task
    return (
        f"restored #{task.id}  {task.title}" if outcome.changed else f"#{task.id} is not in the bin"
    )


def format_task_table(tasks: Sequence[Task], now: datetime, view: View = View.ACTIVE) -> list[str]:
    """Lay tasks out as aligned lines: ID, priority, time, title.

    Columns are separated by two spaces. The ID, priority and time columns are
    padded to the width of their widest entry so that every title starts in the
    same place; the title comes last and is never padded or cut, so no line ends
    with a space. Priority shows as ``high`` or ``low`` (``-`` for medium). The
    time column depends on the view: the due time for the active list (``-``
    when there is none, followed by ``(overdue)`` once it has come), the
    completion time for the done view, and the removal time for the bin (followed
    by ``(done)`` for a task that was also done). Times are written as in
    ``format_due``.

    The tasks are shown in the order given; sorting is the caller's job.

    Args:
        tasks: The tasks to show.
        now: The current time, used for the overdue marker and the year rule.
        view: Which view the tasks belong to.

    Returns:
        One line per task, or the view's single empty message if there are none.
    """
    if not tasks:
        return [_EMPTY[view]]
    rows = [(f"#{task.id}", _priority_cell(task), _time_cell(task, now, view)) for task in tasks]
    widths = [max(len(row[column]) for row in rows) for column in range(3)]
    return [
        _COLUMN_GAP.join(cell.ljust(width) for cell, width in zip(row, widths, strict=True))
        + _COLUMN_GAP
        + task.title
        for row, task in zip(rows, tasks, strict=True)
    ]


def _priority_cell(task: Task) -> str:
    """``high`` or ``low``, or a dash for the default (medium) priority."""
    return _NOTHING if task.priority == DEFAULT_PRIORITY else task.priority.label


def _time_cell(task: Task, now: datetime, view: View) -> str:
    """The time shown for a task in a view: due, completed or removed."""
    if view is View.DONE and task.completed is not None:
        return format_due(task.completed, now)
    if view is View.BIN and task.removed is not None:
        done = " (done)" if task.is_done else ""
        return f"{format_due(task.removed, now)}{done}"
    return _due_cell(task, now)


def _due_cell(task: Task, now: datetime) -> str:
    """The due time, with ``(overdue)`` after it if it has come, or a dash if there is none."""
    if task.due is None:
        return _NOTHING
    text = format_due(task.due, now)
    return f"{text} (overdue)" if task.is_overdue(now) else text
