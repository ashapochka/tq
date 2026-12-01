"""Application layer: the actions that change a task's state (done, bin), with their ID limit."""

from collections.abc import Sequence
from datetime import datetime

from tq.domain.settings import Settings
from tq.domain.task import Outcome
from tq.domain.task_ids import check_id_count
from tq.storage.task_store import TaskStore


class StateChangeService:
    """The state changes of tasks: complete, remove, restore and undo.

    ``TaskService`` holds one as ``changes``; callers reach it there.
    """

    def __init__(self, store: TaskStore, settings: Settings) -> None:
        """Create a service on top of a store.

        Args:
            store: Where tasks are kept. ``TaskService`` builds this service on its own
                store and closes that store; this class never closes it.
            settings: The configured values the service's checks use.
        """
        self._store = store
        self._settings = settings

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
