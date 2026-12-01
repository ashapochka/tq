"""Persistence layer: the state changes of stored tasks (done, removed, restored)."""

import sqlite3
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from tq.domain.settings import Settings
from tq.domain.task import Outcome, Task
from tq.storage import erasure, rescheduling, transitions
from tq.storage.failures import reported_as_tq_errors


class TaskChanges:
    """The state changes of a store's tasks, on the store's own connection.

    A ``TaskStore`` creates one and offers it as ``store.changes``. It opens and
    closes nothing: it is valid while its store is open.
    """

    def __init__(self, connection: sqlite3.Connection, db_path: Path, settings: Settings) -> None:
        """Create the changes on an open connection.

        Args:
            connection: The store's open connection. Closing it stays with the store.
            db_path: The database file, named in the errors reported.
            settings: The configured values the error messages use.
        """
        self._connection = connection
        self._db_path = db_path
        self._settings = settings

    def complete(self, ids: Sequence[int], now: datetime) -> list[Outcome]:
        """Mark tasks done, all or none.

        A task that is already done is left alone, keeping its first completion
        time. An ID given twice counts once.

        Args:
            ids: The IDs of the tasks to mark.
            now: The completion time. Must be timezone-aware.

        Returns:
            One outcome per distinct ID, in the order first given.

        Raises:
            ValueError: If ``now`` is not timezone-aware.
            UnknownTaskError: If any ID has no task. Nothing is changed.
            TaskInBinError: If any task is in the bin. Nothing is changed.
            DataNotWritableError: If this user may not write the data. Nothing is changed.
            NotADatabaseError: If the file is not a tq database. Nothing is changed.
            DatabaseBusyError: If another program keeps it locked. Nothing is changed.
            DatabaseFailedError: If the file cannot be read or written. Nothing is changed.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            return transitions.complete(self._connection, ids, now)

    def remove(self, ids: Sequence[int], now: datetime) -> list[Outcome]:
        """Move tasks to the bin, all or none. Nothing is erased.

        A task already in the bin is left alone, keeping its first removal time.
        A done task stays done. An ID given twice counts once.

        Args:
            ids: The IDs of the tasks to move.
            now: The removal time. Must be timezone-aware.

        Returns:
            One outcome per distinct ID, in the order first given.

        Raises:
            ValueError: If ``now`` is not timezone-aware.
            UnknownTaskError: If any ID has no task. Nothing is changed.
            DataNotWritableError: If this user may not write the data. Nothing is changed.
            NotADatabaseError: If the file is not a tq database. Nothing is changed.
            DatabaseBusyError: If another program keeps it locked. Nothing is changed.
            DatabaseFailedError: If the file cannot be read or written. Nothing is changed.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            return transitions.remove(self._connection, ids, now)

    def restore(self, ids: Sequence[int]) -> list[Outcome]:
        """Take tasks out of the bin, all or none.

        Only the removal is undone: a task that was done stays done. A task that
        is not in the bin is left alone. An ID given twice counts once.

        Args:
            ids: The IDs of the tasks to take out.

        Returns:
            One outcome per distinct ID, in the order first given.

        Raises:
            UnknownTaskError: If any ID has no task. Nothing is changed.
            DataNotWritableError: If this user may not write the data. Nothing is changed.
            NotADatabaseError: If the file is not a tq database. Nothing is changed.
            DatabaseBusyError: If another program keeps it locked. Nothing is changed.
            DatabaseFailedError: If the file cannot be read or written. Nothing is changed.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            return transitions.restore(self._connection, ids)

    def undo_done(self, ids: Sequence[int]) -> list[Outcome]:
        """Put done tasks back on the active list, all or none.

        Only the completion is undone. A task that is not done is left alone. An ID
        given twice counts once.

        Args:
            ids: The IDs of the tasks.

        Returns:
            One outcome per distinct ID, in the order first given.

        Raises:
            UnknownTaskError: If any ID has no task. Nothing is changed.
            TaskInBinError: If any task is in the bin. Nothing is changed.
            DataNotWritableError: If this user may not write the data. Nothing is changed.
            NotADatabaseError: If the file is not a tq database. Nothing is changed.
            DatabaseBusyError: If another program keeps it locked. Nothing is changed.
            DatabaseFailedError: If the file cannot be read or written. Nothing is changed.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            return transitions.undo_done(self._connection, ids)

    def reschedule(self, ids: Sequence[int], due: datetime | None) -> list[Task]:
        """Give active tasks a new due time, or none, all or none.

        The reminded mark is cleared, so ``watch`` reminds each task at its new time.

        Args:
            ids: The IDs of the tasks. An ID given twice counts once.
            due: The new due time (timezone-aware), or ``None`` to remove it.

        Returns:
            The tasks as they are afterwards, in the order each ID first appears.

        Raises:
            ValueError: If ``due`` is not timezone-aware.
            UnknownTaskError: If any ID has no task. Nothing is changed.
            TaskInBinError: If any task is in the bin. Nothing is changed.
            TaskDoneError: If any task is done. Nothing is changed.
            DataNotWritableError: If this user may not write the data. Nothing is changed.
            NotADatabaseError: If the file is not a tq database. Nothing is changed.
            DatabaseBusyError: If another program keeps it locked. Nothing is changed.
            DatabaseFailedError: If the file cannot be read or written. Nothing is changed.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            return rescheduling.reschedule(self._connection, ids, due)

    def bin_tasks(self, ids: Sequence[int]) -> list[Task]:
        """Read tasks and check that every one is in the bin. Nothing is changed.

        Args:
            ids: The IDs of the tasks. An ID given twice counts once.

        Returns:
            The tasks, in the order each ID first appears.

        Raises:
            UnknownTaskError: If any ID has no task.
            TaskNotInBinError: If any task is not in the bin.
            DataNotWritableError: If this user may not write the data.
            NotADatabaseError: If the file is not a tq database.
            DatabaseBusyError: If another program keeps it locked.
            DatabaseFailedError: If the file cannot be read or written.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            return erasure.bin_tasks(self._connection, ids)

    def purge(self, ids: Sequence[int]) -> list[Task]:
        """Erase tasks from the bin for good, all or none.

        Args:
            ids: The IDs of the tasks. An ID given twice counts once.

        Returns:
            The erased tasks, in the order each ID first appears.

        Raises:
            UnknownTaskError: If any ID has no task. Nothing is erased.
            TaskNotInBinError: If any task is not in the bin. Nothing is erased.
            DataNotWritableError: If this user may not write the data. Nothing is erased.
            NotADatabaseError: If the file is not a tq database. Nothing is erased.
            DatabaseBusyError: If another program keeps it locked. Nothing is erased.
            DatabaseFailedError: If the file cannot be read or written. Nothing is erased.
        """
        with reported_as_tq_errors(self._db_path, self._settings):
            return erasure.purge(self._connection, ids)
