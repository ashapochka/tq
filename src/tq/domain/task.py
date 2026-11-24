"""Domain layer: the task value object and the rules for task titles."""

from dataclasses import dataclass
from datetime import datetime

from tq.domain.errors import InvalidTitleError
from tq.domain.priority import DEFAULT_PRIORITY, Priority


@dataclass(frozen=True)
class Task:
    """A task as stored: an immutable value.

    Attributes:
        id: The task's number. Assigned by storage, always greater than the ID
            of any task created before it, and never reused.
        title: What the task is. Never empty and has no leading or trailing
            whitespace.
        due: When the task is due, as a timezone-aware moment, or ``None`` for a
            task with no due time.
        created: When the task was created, as a timezone-aware moment.
        priority: How important the task is. ``MEDIUM`` unless chosen otherwise.
    """

    id: int
    title: str
    due: datetime | None
    created: datetime
    priority: Priority = DEFAULT_PRIORITY


def validate_title(raw: str) -> str:
    """Check a title entered by the user and return it cleaned up.

    Leading and trailing whitespace is removed. Whitespace inside the title is
    kept exactly as typed.

    Args:
        raw: The title as the user typed it.

    Returns:
        The trimmed title.

    Raises:
        InvalidTitleError: If nothing is left after trimming.
    """
    title = raw.strip()
    if not title:
        raise InvalidTitleError("A title is required.")
    return title
