"""Application layer: checking a new task's title, priority and due text before it is stored."""

from dataclasses import dataclass
from datetime import datetime

from tq.domain.priority import DEFAULT_PRIORITY, Priority, parse_priority
from tq.domain.settings import Settings
from tq.domain.task import validate_title
from tq.service.due_text import check_due_text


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
