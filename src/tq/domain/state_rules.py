"""Domain layer: which state changes the tasks allow, as pure checks on tasks just read.

Storage calls these inside its transaction, on the tasks it has just read, so a check
and the write that follows see the same tasks (ADR-08, B-49).
"""

from collections.abc import Sequence

from tq.domain.errors import TaskDoneError, TaskInBinError, TaskNotInBinError
from tq.domain.task import Task


def check_none_in_bin(tasks: Sequence[Task]) -> None:
    """Refuse a change that needs every task out of the bin: ``done`` and ``undo``.

    Args:
        tasks: The tasks the command names, in the order given.

    Raises:
        TaskInBinError: Naming each task that is in the bin, in the order given.
    """
    in_bin = [task.id for task in tasks if task.is_removed]
    if in_bin:
        raise TaskInBinError(in_bin)


def check_none_done(tasks: Sequence[Task]) -> None:
    """Refuse a change that needs every task not done: rescheduling.

    Args:
        tasks: The tasks the command names, in the order given.

    Raises:
        TaskDoneError: Naming each done task, in the order given.
    """
    done = [task.id for task in tasks if task.is_done]
    if done:
        raise TaskDoneError(done)


def check_all_in_bin(tasks: Sequence[Task]) -> None:
    """Refuse a change that needs every task in the bin: ``purge``.

    Args:
        tasks: The tasks the command names, in the order given.

    Raises:
        TaskNotInBinError: Naming each task that is not in the bin, in the order given.
    """
    not_in_bin = [task.id for task in tasks if not task.is_removed]
    if not_in_bin:
        raise TaskNotInBinError(not_in_bin)
