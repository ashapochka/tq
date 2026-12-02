"""Domain layer: reading a task ID the way a person writes it."""

import re
from collections.abc import Sequence

from tq.domain.digits import int_from_digits
from tq.domain.errors import InvalidTaskIdError, TooManyTaskIdsError
from tq.domain.quoting import quoted

_TASK_ID = re.compile(r"#?([0-9]+)")


def looks_like_task_id(word: str) -> bool:
    """Whether a word is written as a task ID, ``3`` or ``#3`` (any number of digits).

    Args:
        word: One word from the command line.

    Returns:
        ``True`` if ``parse_task_id`` would read it. There may be no such task.
    """
    return _TASK_ID.fullmatch(word) is not None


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
        raise InvalidTaskIdError(
            f"{quoted(text)} is not a task ID. Write the number, like 3 or #3."
        )
    return int_from_digits(match.group(1))


def check_id_count(ids: Sequence[int], limit: int) -> None:
    """Refuse a command that names more task IDs than ``limit``.

    Args:
        ids: The IDs a command names, repeats included.
        limit: How many task IDs one command may name; more is refused before
            anything is read.

    Raises:
        TooManyTaskIdsError: If there are more than ``limit``.
    """
    if len(ids) > limit:
        raise TooManyTaskIdsError(limit, len(ids))
