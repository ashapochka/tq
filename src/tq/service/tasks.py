"""Application layer: one method per user action, built from domain and storage.

This layer knows the *sequence* of steps for each action (validate, parse,
store) but nothing about how the command line looks or how the database works.
"""

from collections.abc import Sequence
from datetime import datetime

from tq.domain.settings import Settings
from tq.domain.task import Outcome, Task
from tq.domain.task_ids import check_id_count
from tq.domain.views import View, select
from tq.service.new_task import NewTask
from tq.storage.task_store import TaskStore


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

    def undo_done_tasks(self, ids: Sequence[int]) -> list[Outcome]:
        """Put done tasks back on the active list, all or none.

        Args:
            ids: The IDs of the tasks. A repeated ID counts once.

        Returns:
            One outcome per distinct ID, in the order first given; ``changed`` is
            ``False`` for a task that was not done.

        Raises:
            TooManyTaskIdsError: If more IDs than the configured limit are given.
                Nothing is read.
            UnknownTaskError: If a task does not exist. Nothing is changed.
            TaskInBinError: If a task is in the bin. Nothing is changed.
        """
        check_id_count(ids, self._settings.max_ids_per_command)
        return self._store.changes.undo_done(ids)

    def tasks_to_purge(self, ids: Sequence[int] | None) -> list[Task]:
        """Return the tasks a purge would erase, checked. Nothing is changed.

        Args:
            ids: The IDs of the tasks, or ``None`` for every task in the bin.

        Returns:
            The named tasks in the order first given, or the bin in the order
            ``list --bin`` shows it; an empty list for an empty bin.

        Raises:
            TooManyTaskIdsError: If more IDs than the configured limit are given.
                Nothing is read.
            UnknownTaskError: If a task does not exist.
            TaskNotInBinError: If a task is not in the bin.
        """
        if ids is None:
            return self.list_tasks(View.BIN)
        check_id_count(ids, self._settings.max_ids_per_command)
        return self._store.changes.bin_tasks(ids)

    def purge_tasks(self, ids: Sequence[int]) -> list[Task]:
        """Erase tasks from the bin for good, all or none.

        Args:
            ids: The IDs ``tasks_to_purge`` returned. No limit is checked: ``--all``
                may name more tasks than one command may type.

        Returns:
            The erased tasks, in the order given.

        Raises:
            UnknownTaskError: If a task no longer exists. Nothing is erased.
            TaskNotInBinError: If a task is no longer in the bin. Nothing is erased.
        """
        return self._store.changes.purge(ids)

    def close(self) -> None:
        """Release the store. The service cannot be used afterwards."""
        self._store.close()
