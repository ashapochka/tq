"""Application layer: one method per user action, built from domain and storage.

This layer knows the *sequence* of steps for each action (validate, parse,
store) but nothing about how the command line looks or how the database works.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from tq.domain.priority import DEFAULT_PRIORITY, Priority, parse_priority
from tq.domain.settings import Settings
from tq.domain.task import Outcome, Task, validate_title
from tq.domain.task_ids import check_id_count
from tq.domain.views import View, select
from tq.service.due_text import check_due_text
from tq.storage.task_store import TaskStore


@dataclass(frozen=True)
class NewTask:
    """A task checked and ready to store: clean title, due moment in UTC or None, priority."""

    title: str
    due: datetime | None
    priority: Priority


def check_new_task(
    title: str,
    due_text: str | None,
    now: datetime,
    priority_text: str | None,
    settings: Settings,
) -> NewTask:
    """Check the title, priority and due text in that order; raise the first error.

    Args:
        title: The title as typed.
        due_text: The text of the ``--due`` option, or ``None`` for no due time.
        now: The current time. Must be timezone-aware.
        priority_text: The text of the ``--priority`` option, or ``None`` for medium.
        settings: The configured default due time and command name.

    Returns:
        The task, ready for ``TaskService.store_new_task``.

    Raises:
        InvalidTitleError: If the title is empty.
        InvalidPriorityError: If the priority text is not accepted.
        DueTimeError: If the due text is not accepted or not in the future.
    """
    clean_title = validate_title(title)
    priority = DEFAULT_PRIORITY if priority_text is None else parse_priority(priority_text)
    due = None if due_text is None else check_due_text(due_text, now, settings)
    return NewTask(clean_title, due, priority)


class TaskService:
    """The things a user can do with tasks.

    A service uses the ``TaskStore`` it was given, which makes it easy to test
    with a store on a temporary database. Call ``close`` when done.
    """

    def __init__(self, store: TaskStore, settings: Settings) -> None:
        """Create a service on top of a store.

        Args:
            store: Where tasks are kept. The service takes over closing it.
            settings: The configured values the service's checks use.
        """
        self._store = store
        self._settings = settings

    def add_task(
        self,
        title: str,
        due_text: str | None,
        now: datetime,
        priority_text: str | None = None,
    ) -> Task:
        """Create a task, checking the title, priority and due text first.

        Nothing is stored unless all three are valid. They are checked in that
        order, so a request with several things wrong reports the first one.

        Args:
            title: The title as typed. Surrounding whitespace is removed.
            due_text: The text of the ``--due`` option, or ``None`` for a task
                with no due time.
            now: The current time. Must be timezone-aware. It is also the task's
                creation time and the reference for relative due times.
            priority_text: The text of the ``--priority`` option, or ``None`` for
                the default (medium).

        Returns:
            The stored task, with its newly assigned ID.

        Raises:
            InvalidTitleError: If the title is empty.
            InvalidPriorityError: If the priority text is not accepted.
            DueTimeError: If the due text is not accepted or not in the future.
            ValueError: If ``now`` is not timezone-aware.
        """
        return self.store_new_task(
            check_new_task(title, due_text, now, priority_text, self._settings), now
        )

    def store_new_task(self, new: NewTask, now: datetime) -> Task:
        """Store a task that ``check_new_task`` has accepted.

        Args:
            new: The checked task.
            now: The creation time. Must be timezone-aware.

        Returns:
            The stored task, with its newly assigned ID.
        """
        return self._store.add(new.title, new.due, now, new.priority)

    def list_tasks(self, view: View = View.ACTIVE) -> list[Task]:
        """Return the tasks of one view of the list. Nothing is changed.

        Args:
            view: The active tasks (the default, most urgent first), the done
                tasks, or the bin (each most recent first).

        Returns:
            The tasks of that view in its order; an empty list if there are none.
        """
        return select(self._store.all_tasks(), view)

    def complete_tasks(self, ids: Sequence[int], now: datetime) -> list[Outcome]:
        """Mark tasks done, all or none.

        Args:
            ids: The IDs of the tasks. A repeated ID counts once.
            now: The completion time. Must be timezone-aware.

        Returns:
            One outcome per distinct ID, in the order first given; ``changed`` is
            ``False`` for a task that was already done.

        Raises:
            TooManyTaskIdsError: If more IDs than the configured limit are given.
                Nothing is read.
            UnknownTaskError: If a task does not exist. Nothing is changed.
            TaskInBinError: If a task is in the bin. Nothing is changed.
        """
        check_id_count(ids, self._settings.max_ids_per_command)
        return self._store.changes.complete(ids, now)

    def remove_tasks(self, ids: Sequence[int], now: datetime) -> list[Outcome]:
        """Move tasks to the bin, all or none. Nothing is erased.

        Args:
            ids: The IDs of the tasks. A repeated ID counts once.
            now: The removal time. Must be timezone-aware.

        Returns:
            One outcome per distinct ID, in the order first given; ``changed`` is
            ``False`` for a task that was already in the bin.

        Raises:
            TooManyTaskIdsError: If more IDs than the configured limit are given.
                Nothing is read.
            UnknownTaskError: If a task does not exist. Nothing is changed.
        """
        check_id_count(ids, self._settings.max_ids_per_command)
        return self._store.changes.remove(ids, now)

    def restore_tasks(self, ids: Sequence[int]) -> list[Outcome]:
        """Take tasks out of the bin, all or none. A done task stays done.

        Args:
            ids: The IDs of the tasks. A repeated ID counts once.

        Returns:
            One outcome per distinct ID, in the order first given; ``changed`` is
            ``False`` for a task that was not in the bin.

        Raises:
            TooManyTaskIdsError: If more IDs than the configured limit are given.
                Nothing is read.
            UnknownTaskError: If a task does not exist. Nothing is changed.
        """
        check_id_count(ids, self._settings.max_ids_per_command)
        return self._store.changes.restore(ids)

    def close(self) -> None:
        """Release the store. The service cannot be used afterwards."""
        self._store.close()
