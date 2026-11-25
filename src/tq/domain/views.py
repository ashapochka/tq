"""Domain layer: the three views of the task list, and which tasks each one shows."""

from collections.abc import Iterable
from enum import Enum

from tq.domain.ordering import sort_by_completion, sort_by_removal, sort_by_urgency
from tq.domain.task import Task


class View(Enum):
    """Which part of the stored tasks a list shows."""

    ACTIVE = "active"
    """Tasks that are neither done nor in the bin, most urgent first."""

    DONE = "done"
    """Done tasks that are not in the bin, most recently completed first."""

    BIN = "bin"
    """Tasks in the bin, whether or not they were done, most recently removed first."""


def select(tasks: Iterable[Task], view: View) -> list[Task]:
    """Choose the tasks a view shows, in the order that view uses.

    Args:
        tasks: Every stored task. The collection itself is not changed.
        view: Which view to build.

    Returns:
        A new list with the tasks of that view.
    """
    chosen = list(tasks)
    if view is View.ACTIVE:
        return sort_by_urgency(task for task in chosen if task.is_active)
    if view is View.DONE:
        return sort_by_completion(task for task in chosen if task.is_done and not task.is_removed)
    return sort_by_removal(task for task in chosen if task.is_removed)
