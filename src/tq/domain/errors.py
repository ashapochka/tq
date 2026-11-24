"""Domain layer: the errors a user can cause, all derived from one base class.

The command line layer catches ``TqError`` and turns it into a single line on
standard error, so any error meant for the user must derive from it.
"""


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
