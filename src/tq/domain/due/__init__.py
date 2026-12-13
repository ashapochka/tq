"""Domain layer: parsing of due-time text into a moment in time.

The accepted forms are listed in ``ACCEPTED_FORMS_HELP``. A due text is read in
this order:

1. ``normalize`` cleans it up (case, spaces, ``@``, the filler word ``at``);
2. ``offsets`` takes the whole text if it is an offset from now (``+1h30m``);
3. otherwise ``dates`` reads a date from the front and ``times`` a time of day
   after it, and anything left over is an error;
4. ``resolve`` combines them against the current time.

This package is pure: it reads no clock and does no I/O. The current time is
always passed in.
"""

from datetime import UTC, date, datetime, time

from tq.domain.due.dates import parse_date_part
from tq.domain.due.normalize import normalize
from tq.domain.due.offsets import parse_offset
from tq.domain.due.resolve import require_future, resolve
from tq.domain.due.times import parse_time_part
from tq.domain.errors import DueTimeError, DueTooFarError, UnrecognizedDueError
from tq.domain.quoting import quoted
from tq.domain.settings import Settings

_LIMIT = date(9999, 12, 31)
"""The first local date that is too far away: due times must be before it."""

ACCEPTED_FORMS_HELP = (
    "YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, "
    "not in the minute "
    "(for example 2026-11-25 09:00 or 2027.1.31 9:00), "
    "a day or date with an optional time "
    "(tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, "
    "or HH:MM"
)
"""The accepted forms in words, used in error messages and help."""


def parse_due(text: str, now: datetime, settings: Settings) -> datetime:
    """Turn the text of a ``--due`` option into the moment it means.

    "Local" means the system time zone. See ``ACCEPTED_FORMS_HELP`` for the
    forms, and the ``dates``, ``times``, ``offsets`` and ``resolve`` modules for
    the rules behind them.

    Args:
        text: What the user typed after ``--due``, with the words joined by
            spaces.
        now: The current time. Must be timezone-aware.
        settings: The configured default due time and command name.

    Returns:
        The due moment as a timezone-aware datetime in UTC, strictly after
        ``now``.

    Raises:
        ValueError: If ``now`` is not timezone-aware (a programming error).
        AmbiguousDueError: If the text starts with a numeric date that does not
            start with a four-digit year, such as ``25/11``.
        UnrecognizedDueError: If some or all of the text is not in any accepted form.
        DueTimeError: If the text is not an accepted form, is not a real date
            or time, is too far away to represent, or is not after ``now``.
    """
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    shown = text.strip()
    try:
        due = _read(shown, normalize(text), now.astimezone(), settings.default_due_time)
    except OverflowError as error:  # the moment cannot be computed at all
        raise _too_far(shown, settings.command) from error
    except ValueError as error:
        raise DueTimeError(
            f"{quoted(shown)} is not a real date and time. Use {ACCEPTED_FORMS_HELP}."
        ) from error
    if due.date() >= _LIMIT:
        raise _too_far(shown, settings.command)
    require_future(due, now)
    return due.astimezone(UTC)


def longest_valid_prefix(words: list[str], now: datetime, settings: Settings) -> int:
    """Count how many leading words, short of all of them, are a valid due time.

    This lets the caller notice a due text that swallowed title words, as in
    ``--due tomorrow 9am call dentist``, where the first two words are a due
    time and the rest are not.

    Args:
        words: The words of a due text.
        now: The current time. Must be timezone-aware.
        settings: The configured default due time and command name.

    Returns:
        The length of the longest proper prefix of ``words`` that parses as a due
        time, or 0 if there is none.
    """
    for length in range(len(words) - 1, 0, -1):
        try:
            parse_due(" ".join(words[:length]), now, settings)
        except DueTimeError:
            continue
        return length
    return 0


def _too_far(shown: str, program: str) -> DueTooFarError:
    """The error for a due text at or past the limit, built only when it is raised."""
    return DueTooFarError(
        f"{quoted(shown)} is too far in the future; {program} accepts due times before 31 Dec 9999."
    )


def _read(shown: str, text: str, local_now: datetime, default_time: time) -> datetime:
    """Read normalized text as an offset, or as a date part and a time part, then resolve it."""
    if (due := parse_offset(text, local_now)) is not None:
        return due
    date_part, words = parse_date_part(text.split(), local_now.date())
    time_part, words = parse_time_part(words)
    if words or (date_part is None and time_part is None):
        raise UnrecognizedDueError(
            f"Unrecognized due time {quoted(shown)}. Use {ACCEPTED_FORMS_HELP}."
        )
    return resolve(date_part, time_part, local_now, default_time)
