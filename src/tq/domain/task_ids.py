"""Domain layer: reading a task ID the way a person writes it."""

import re

from tq.domain.errors import InvalidTaskIdError

_TASK_ID = re.compile(r"#?([0-9]+)")


def parse_task_id(text: str) -> int:
    """Read a task ID written ``3`` or ``#3``, the form ``tq list`` prints.

    Args:
        text: One word from the command line.

    Returns:
        The ID as a number. There may be no task with that ID: this only reads
        the text.

    Raises:
        InvalidTaskIdError: If the text is not a whole number with an optional
            leading ``#``.
    """
    match = _TASK_ID.fullmatch(text)
    if match is None:
        raise InvalidTaskIdError(f"{text!r} is not a task ID. Write the number, like 3 or #3.")
    return int(match.group(1))
