"""Domain layer: task priorities and the text a user may type to choose one.

Three levels exist. They are numbered so that the most urgent sorts first:
``HIGH`` is 1, ``MEDIUM`` is 2 and ``LOW`` is 3. The number is what storage
keeps; the names are only for typing and display.
"""

from enum import IntEnum

from tq.domain.errors import InvalidPriorityError
from tq.domain.quoting import quoted


class Priority(IntEnum):
    """How important a task is. A smaller number means more urgent."""

    HIGH = 1
    MEDIUM = 2
    LOW = 3

    @property
    def label(self) -> str:
        """The lowercase name shown to the user, such as ``"high"``."""
        return self.name.lower()


DEFAULT_PRIORITY = Priority.MEDIUM
"""The priority of a task whose creator did not choose one."""

# Everything a user may type, in lowercase: the name, its first letter, its number.
_SPELLINGS = {
    **{priority.label: priority for priority in Priority},
    **{priority.label[0]: priority for priority in Priority},
    **{str(priority.value): priority for priority in Priority},
}


def parse_priority(text: str) -> Priority:
    """Turn what the user typed after ``-p`` into a priority.

    Accepts a name (``high``, ``medium``, ``low``), its first letter (``h``,
    ``m``, ``l``) or its number (``1``, ``2``, ``3``), in any letter case and
    with surrounding whitespace. A number may have leading zeros (``01`` is 1); ``0`` and
    ``00`` are refused.

    Args:
        text: The text as typed.

    Returns:
        The matching priority.

    Raises:
        InvalidPriorityError: If the text is none of the accepted spellings. The
            message names the bad value and lists the accepted ones.
    """
    key = text.strip().lower()
    if key.isdigit():
        key = key.lstrip("0")
    try:
        return _SPELLINGS[key]
    except KeyError:
        raise InvalidPriorityError(
            f"Unknown priority {quoted(text)}. Use high, medium or low (or h, m, l, or 1, 2, 3)."
        ) from None
