"""Domain layer: the errors a user can cause, all derived from one base class.

The command line layer catches ``TqError`` and turns it into a single line on
standard error, so any error meant for the user must derive from it.
"""

from collections.abc import Sequence

from tq import COMMAND_NAME


class TqError(Exception):
    """Base class for every error that is reported to the user as a message.

    The text of the exception is shown to the user as is, so it must be a
    complete, helpful sentence.
    """


class InvalidTitleError(TqError):
    """The task title is empty or contains only whitespace."""


class DueTimeError(TqError):
    """The due time is not in an accepted form, does not exist, or is not in the future."""


class UnrecognizedDueError(DueTimeError):
    """Some or all of the due text is not in any accepted form."""


class AmbiguousDueError(DueTimeError):
    """A numeric date whose day and month order cannot be known, such as ``3/4``."""


class InvalidPriorityError(TqError):
    """The priority is not one of the accepted names, letters or numbers."""


class InvalidTaskIdError(TqError):
    """Some text is not a task ID: it is not a whole number, with or without a leading ``#``."""


class TooManyTaskIdsError(TqError):
    """A command named more task IDs than one command may.

    Attributes:
        limit: The largest number of IDs allowed.
        given: How many were given.
    """

    def __init__(self, limit: int, given: int) -> None:
        """Build the message from the limit and the number given."""
        self.limit = limit
        self.given = given
        super().__init__(f"At most {limit} task IDs can be given at once; {given} were given.")


class UnknownTaskError(TqError):
    """A command named tasks that do not exist.

    Attributes:
        ids: The IDs that do not exist, in the order they were given.
    """

    def __init__(self, ids: Sequence[int]) -> None:
        """Build the message from the missing IDs.

        Args:
            ids: The IDs that do not exist. Must not be empty.

        Raises:
            ValueError: If ``ids`` is empty.
        """
        if not ids:
            raise ValueError("an UnknownTaskError needs at least one ID")
        self.ids = list(ids)
        super().__init__(" ".join(f"There is no task #{task_id}." for task_id in self.ids))


class TaskInBinError(TqError):
    """A command needs tasks that are in the bin to be restored first.

    Attributes:
        ids: The IDs of the tasks that are in the bin, in the order they were given.
    """

    def __init__(self, ids: Sequence[int]) -> None:
        """Build the message from the IDs of the tasks in the bin.

        Args:
            ids: The IDs of tasks in the bin. Must not be empty.

        Raises:
            ValueError: If ``ids`` is empty.
        """
        if not ids:
            raise ValueError("a TaskInBinError needs at least one ID")
        self.ids = list(ids)
        super().__init__(
            ". ".join(
                f"Task #{task_id} is in the bin; restore it first with: "
                f"{COMMAND_NAME} restore {task_id}"
                for task_id in self.ids
            )
        )
