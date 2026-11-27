"""Domain layer: the task value object, its state, and the rules for task titles."""

import unicodedata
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
        completed: When the task was marked done, as a timezone-aware moment, or
            ``None`` if it was not.
        removed: When the task was moved to the bin, as a timezone-aware moment,
            or ``None`` if it was not. Independent of ``completed``: a task can be
            done and removed.
    """

    id: int
    title: str
    due: datetime | None
    created: datetime
    priority: Priority = DEFAULT_PRIORITY
    completed: datetime | None = None
    removed: datetime | None = None

    @property
    def is_done(self) -> bool:
        """Whether the task was marked done (whether or not it is also removed)."""
        return self.completed is not None

    @property
    def is_removed(self) -> bool:
        """Whether the task is in the bin (whether or not it was also done)."""
        return self.removed is not None

    @property
    def is_active(self) -> bool:
        """Whether the task is neither done nor in the bin: it belongs on the default list."""
        return not self.is_done and not self.is_removed

    def is_overdue(self, now: datetime) -> bool:
        """Tell whether the task's due time has come.

        A task is overdue when it has a due time and that time is now or
        earlier. A task with no due time is never overdue.

        Args:
            now: The current time. Must be timezone-aware.

        Returns:
            ``True`` if the due time is at or before ``now``.
        """
        return self.due is not None and self.due <= now


@dataclass(frozen=True)
class Outcome:
    """What a command did to one task: the task afterwards, and whether it changed.

    ``changed`` is ``False`` when the task was already in the state the command
    asked for, so the command can say so instead of pretending to act.

    Attributes:
        task: The task as it is after the command.
        changed: ``True`` if the command changed it.
    """

    task: Task
    changed: bool


def validate_title(raw: str) -> str:
    """Check a title entered by the user and return it cleaned up.

    Each control character (U+0000-U+001F and U+007F-U+009F: tab, line break, Ctrl-A,
    DEL and the rest) becomes one space. Then leading and trailing whitespace is
    removed. Other whitespace inside the title is kept exactly as typed.

    Args:
        raw: The title as the user typed it.

    Returns:
        The cleaned title.

    Raises:
        InvalidTitleError: If nothing is left after trimming.
    """
    title = "".join(" " if unicodedata.category(char) == "Cc" else char for char in raw).strip()
    if not title:
        raise InvalidTitleError("A title is required.")
    return title
