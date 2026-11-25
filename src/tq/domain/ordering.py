"""Domain layer: the orders in which tasks are listed: by urgency, completion or removal."""

from collections.abc import Iterable
from datetime import datetime, timezone

from tq.domain.task import Task

# Sorts after every real due time, so tasks without one come last.
_NO_DUE_TIME = datetime.max.replace(tzinfo=timezone.utc)


def sort_by_urgency(tasks: Iterable[Task]) -> list[Task]:
    """Put tasks in the order a person should look at them.

    The rules, in order of importance:

    1. higher priority first (high, then medium, then low);
    2. within a priority, the soonest due time first, and tasks with no due
       time after all those that have one;
    3. when those are equal, the lowest ID first (the task added earlier).

    Args:
        tasks: The tasks, in any order. The collection itself is not changed.

    Returns:
        A new list with the same tasks in urgency order.
    """
    return sorted(tasks, key=_urgency_key)


def _urgency_key(task: Task) -> tuple[int, datetime, int]:
    """The sort key that expresses the three rules; smaller sorts first."""
    return (int(task.priority), task.due or _NO_DUE_TIME, task.id)


def sort_by_completion(tasks: Iterable[Task]) -> list[Task]:
    """Put done tasks in the order they were finished: latest first.

    Tasks finished at the same moment go highest ID first.

    Args:
        tasks: Tasks that are all done. The collection itself is not changed.

    Returns:
        A new list with the same tasks, most recently completed first.
    """
    return sorted(tasks, key=lambda task: (task.completed or _NO_DUE_TIME, task.id), reverse=True)


def sort_by_removal(tasks: Iterable[Task]) -> list[Task]:
    """Put removed tasks in the order they were removed: latest first.

    Tasks removed at the same moment go highest ID first.

    Args:
        tasks: Tasks that are all in the bin. The collection itself is not changed.

    Returns:
        A new list with the same tasks, most recently removed first.
    """
    return sorted(tasks, key=lambda task: (task.removed or _NO_DUE_TIME, task.id), reverse=True)
