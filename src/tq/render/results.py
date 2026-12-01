"""The line a command prints for its result: added, done, undone, removed, restored.

Pure functions that return strings. Part of the presentation layer (see ``tq.render``).
"""

from datetime import datetime

from tq.domain.priority import DEFAULT_PRIORITY
from tq.domain.task import Outcome, Task
from tq.render.table import format_due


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


def format_rescheduled(task: Task, now: datetime) -> str:
    """Describe a rescheduled task in one line.

    Args:
        task: The task as it is after the change.
        now: The current time, passed on to ``format_due``.

    Returns:
        For example ``rescheduled #1  call dentist  [high]  (due Wed 25 Nov 10:00)``, or
        ``rescheduled #1  call  (no due time)``.
    """
    line = f"rescheduled #{task.id}  {task.title}"
    if task.priority != DEFAULT_PRIORITY:
        line += f"  [{task.priority.label}]"
    if task.due is None:
        return f"{line}  (no due time)"
    return f"{line}  (due {format_due(task.due, now)})"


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
