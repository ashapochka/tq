"""Presentation helpers: pure functions that turn tasks and times into text for the screen.

Nothing here reads input or prints. The functions return strings and ``cli`` does
the printing, which keeps the wording easy to test on its own. This module may use
the domain but nothing else of ours (an architecture test checks that).
"""

from collections.abc import Sequence
from datetime import datetime

from tq.domain.priority import DEFAULT_PRIORITY
from tq.domain.task import Task

NO_TASKS = "No tasks."
"""What the list says when nothing is stored."""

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


def format_task_table(tasks: Sequence[Task], now: datetime) -> list[str]:
    """Lay tasks out as aligned lines: ID, priority, due time, title.

    Columns are separated by two spaces. The ID, priority and due columns are
    padded to the width of their widest entry so that every title starts in the
    same place; the title comes last and is never padded or cut, so no line ends
    with a space. Priority shows as ``high`` or ``low`` (``-`` for medium). The
    due time shows as in ``format_due`` (``-`` when there is none), followed by
    ``(overdue)`` if the task's due time has come.

    The tasks are shown in the order given; sorting is the caller's job.

    Args:
        tasks: The tasks to show.
        now: The current time, used for the overdue marker and the year rule.

    Returns:
        One line per task, or ``["No tasks."]`` if there are none.
    """
    if not tasks:
        return [NO_TASKS]
    rows = [(f"#{task.id}", _priority_cell(task), _due_cell(task, now)) for task in tasks]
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


def _due_cell(task: Task, now: datetime) -> str:
    """The due time, with ``(overdue)`` after it if it has come, or a dash if there is none."""
    if task.due is None:
        return _NOTHING
    text = format_due(task.due, now)
    return f"{text} (overdue)" if task.is_overdue(now) else text
