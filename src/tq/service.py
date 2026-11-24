"""Application layer: one method per user action, built from domain and storage.

This layer knows the *sequence* of steps for each action (validate, parse,
store) but nothing about how the command line looks or how the database works.
"""

from datetime import datetime

from tq.domain.due import parse_due
from tq.domain.priority import DEFAULT_PRIORITY, parse_priority
from tq.domain.task import Task, validate_title
from tq.storage.paths import database_path
from tq.storage.task_store import TaskStore


class TaskService:
    """The things a user can do with tasks.

    A service uses the ``TaskStore`` it was given, which makes it easy to test
    with a store on a temporary database. Call ``close`` when done.
    """

    def __init__(self, store: TaskStore) -> None:
        """Create a service on top of a store.

        Args:
            store: Where tasks are kept. The service takes over closing it.
        """
        self._store = store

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
        clean_title = validate_title(title)
        priority = DEFAULT_PRIORITY if priority_text is None else parse_priority(priority_text)
        due = None if due_text is None else parse_due(due_text, now)
        return self._store.add(clean_title, due, now, priority)

    def close(self) -> None:
        """Release the store. The service cannot be used afterwards."""
        self._store.close()


def open_task_service() -> TaskService:
    """Create a service on the user's real task database.

    This is where the default database location is chosen, so that the command
    line layer does not need to know about storage at all.

    Returns:
        A service on the database in the data directory, created on first use.

    Raises:
        DataDirectoryError: If the data directory is in a refused location.
    """
    return TaskService(TaskStore(database_path()))
