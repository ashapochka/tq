"""The task table and the writing of times: the lists a command shows.

Pure functions that return strings. Part of the presentation layer (see ``tq.render``).
"""

from collections.abc import Sequence
from datetime import datetime

from tq.domain.priority import DEFAULT_PRIORITY
from tq.domain.task import Task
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
    return _aligned(tasks, [_time_cell(task, now, view) for task in tasks])


def format_task_lines(tasks: Sequence[Task], now: datetime) -> list[str]:
    """Lay tasks out as the active list does, with each task's state after its due time.

    The time cell is the due time as ``format_task_table`` writes it (``-`` when there
    is none), followed by ``(overdue)`` for an active overdue task only, ``(done)``,
    ``(in the bin)`` or ``(done, in the bin)``: a done task past its due time is not
    overdue. The columns are aligned as in ``format_task_table``.

    Args:
        tasks: The tasks to show, in any state. The caller names at least one.
        now: The current time, used for the overdue marker and the year rule.

    Returns:
        One line per task, in the order given.
    """
    return _aligned(tasks, [_state_cell(task, now) for task in tasks])


def _aligned(tasks: Sequence[Task], time_cells: Sequence[str]) -> list[str]:
    """Pad the ID, priority and time columns to their widest entry and add each title."""
    rows = [
        (f"#{task.id}", _priority_cell(task), time_cell)
        for task, time_cell in zip(tasks, time_cells, strict=True)
    ]
    widths = [max(len(row[column]) for row in rows) for column in range(3)]
    return [
        _COLUMN_GAP.join(cell.ljust(width) for cell, width in zip(row, widths, strict=True))
        + _COLUMN_GAP
        + task.title
        for row, task in zip(rows, tasks, strict=True)
    ]


def _state_cell(task: Task, now: datetime) -> str:
    """The due time of a task in any state, followed by its state mark."""
    if task.is_active:
        return _due_cell(task, now)
    due = _NOTHING if task.due is None else format_due(task.due, now)
    if task.is_removed:
        return f"{due} (done, in the bin)" if task.is_done else f"{due} (in the bin)"
    return f"{due} (done)"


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
