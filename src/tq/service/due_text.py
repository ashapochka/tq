"""Application layer: reading the text of a ``--due`` option."""

from datetime import datetime

from tq.domain.due import longest_valid_prefix, parse_due
from tq.domain.errors import UnrecognizedDueError


def check_due_text(due_text: str, now: datetime) -> datetime:
    """Read the text of a ``--due`` option, explaining the likely mistake if it fails.

    Needs no store, so it can run before anything is opened or asked for, and
    ``when`` can use it to preview a due time without touching the database.

    The extra explanation covers a common slip: ``--due tomorrow 9am call
    dentist``, where ``--due`` took the title words too. If the text is not
    understood but its first words are a valid due time, the error says so and
    tells how to separate the title.

    Args:
        due_text: The words after ``--due``, joined by spaces.
        now: The current time. Must be timezone-aware.

    Returns:
        The due moment as a timezone-aware datetime in UTC, after ``now``.

    Raises:
        DueTimeError: If the text is not a valid due time. ``AmbiguousDueError``
            and ``UnrecognizedDueError`` are its more specific forms.
        ValueError: If ``now`` is not timezone-aware.
    """
    try:
        return parse_due(due_text, now)
    except UnrecognizedDueError as error:
        words = due_text.split()
        understood = longest_valid_prefix(words, now)
        if understood == 0:
            raise
        prefix = " ".join(words[:understood])
        raise UnrecognizedDueError(
            f"{error} Only {prefix!r} reads as a due time. If the rest is your title, "
            "put the title first, or write -- after the due time."
        ) from error
