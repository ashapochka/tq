"""Application layer: reading the text of a ``--due`` option."""

from datetime import datetime

from tq.domain.due import longest_valid_prefix, parse_due
from tq.domain.errors import PartlyRecognizedDueError, UnrecognizedDueError
from tq.domain.quoting import quoted
from tq.domain.settings import Settings


def check_due_text(due_text: str, now: datetime, settings: Settings) -> datetime:
    """Read the text of a ``--due`` option, explaining the likely mistake if it fails.

    Needs no store, so it can run before anything is opened or asked for, and
    ``when`` can use it to preview a due time without touching the database.

    The extra explanation covers a common slip: ``--due tomorrow 9am call
    dentist``, where ``--due`` took the title words too. If the text is not
    understood but its first words are a valid due time, the error says which
    words read as a due time; the caller adds any advice about the title.

    Args:
        due_text: The words after ``--due``, joined by spaces.
        now: The current time. Must be timezone-aware.
        settings: The configured default due time and command name.

    Returns:
        The due moment as a timezone-aware datetime in UTC, after ``now``.

    Raises:
        DueTimeError: If the text is not a valid due time. ``AmbiguousDueError``
            and ``UnrecognizedDueError`` (``PartlyRecognizedDueError`` when the
            first words are a valid due time) are its more specific forms.
        ValueError: If ``now`` is not timezone-aware.
    """
    try:
        return parse_due(due_text, now, settings)
    except UnrecognizedDueError as error:
        words = due_text.split()
        understood = longest_valid_prefix(words, now, settings)
        if understood == 0:
            raise
        prefix = " ".join(words[:understood])
        raise PartlyRecognizedDueError(
            f"{error} Only {quoted(prefix)} reads as a due time.",
            prefix,
            " ".join(words[understood:]),
        ) from error


def check_due_or_none(due_text: str, now: datetime, settings: Settings) -> datetime | None:
    """Read a ``--due`` text that may also be ``none`` (any letter case): no due time.

    Args:
        due_text: The words after ``--due``, joined by spaces.
        now: The current time. Must be timezone-aware.
        settings: The configured default due time and command name.

    Returns:
        ``None`` for ``none``; otherwise what ``check_due_text`` returns.

    Raises:
        DueTimeError: As ``check_due_text`` raises it.
        ValueError: If ``now`` is not timezone-aware.
    """
    if due_text.strip().casefold() == "none":
        return None
    return check_due_text(due_text, now, settings)
