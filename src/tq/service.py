"""Application layer: one method per user action, built from domain and storage.

This layer knows the *sequence* of steps for each action (validate, parse,
store) but nothing about how the command line looks or how the database works.
"""

from datetime import datetime

from tq.domain.due import longest_valid_prefix, parse_due
from tq.domain.errors import UnrecognizedDueError
from tq.domain.ordering import sort_by_urgency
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
        due = None if due_text is None else check_due_text(due_text, now)
        return self._store.add(clean_title, due, now, priority)

    def list_tasks(self) -> list[Task]:
        """Return every stored task, most urgent first.

        The order is the one ``sort_by_urgency`` defines: priority, then soonest
        due time (tasks without one last), then ID. Nothing is changed.

        Returns:
            The tasks in that order; an empty list if nothing is stored.
        """
        return sort_by_urgency(self._store.all_tasks())

    def close(self) -> None:
        """Release the store. The service cannot be used afterwards."""
        self._store.close()


def check_due_text(due_text: str, now: datetime) -> datetime:
    """Read the text of a ``--due`` option, explaining the likely mistake if it fails.

    Needs no store, so it can run before anything is opened or asked for, and
    ``when`` can use it to preview a due time without touching the database.

    The extra explanation covers a common slip: ``--due tomorrow 9am call
    dentist``, where ``--due`` took the title words too. If the text is not
    understood but its first words are a valid due time, the error says so and
    tells how to separate the title.

    Args:
        due_text: The words after ``--due``, joined by spaces.
        now: The current time. Must be timezone-aware.

    Returns:
        The due moment as a timezone-aware datetime in UTC, after ``now``.

    Raises:
        DueTimeError: If the text is not a valid due time. ``AmbiguousDueError``
            and ``UnrecognizedDueError`` are its more specific forms.
        ValueError: If ``now`` is not timezone-aware.
    """
    try:
        return parse_due(due_text, now)
    except UnrecognizedDueError as error:
        words = due_text.split()
        understood = longest_valid_prefix(words, now)
        if understood == 0:
            raise
        prefix = " ".join(words[:understood])
        raise UnrecognizedDueError(
            f"{error} Only {prefix!r} reads as a due time. If the rest is your title, "
            "put the title first, or write -- after the due time."
        ) from error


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
