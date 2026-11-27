"""Domain layer: reading a task ID the way a person writes it."""

import re
from collections.abc import Sequence

from tq.domain.digits import int_from_digits
from tq.domain.errors import InvalidTaskIdError, TooManyTaskIdsError

_TASK_ID = re.compile(r"#?([0-9]+)")

MAX_IDS_PER_COMMAND = 1000
"""How many task IDs one command may name; more is refused before anything is read."""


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
    return int_from_digits(match.group(1))


def check_id_count(ids: Sequence[int]) -> None:
    """Refuse a command that names more task IDs than ``MAX_IDS_PER_COMMAND``.

    Args:
        ids: The IDs a command names, repeats included.

    Raises:
        TooManyTaskIdsError: If there are more than ``MAX_IDS_PER_COMMAND``.
    """
    if len(ids) > MAX_IDS_PER_COMMAND:
        raise TooManyTaskIdsError(MAX_IDS_PER_COMMAND, len(ids))
