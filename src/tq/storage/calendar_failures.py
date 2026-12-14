"""Storage layer: how a network failure or a Google answer becomes one of tq's own errors.

Every text is a cause only: the program's name comes in as an argument and no text names a
command (the command line adds the hint). No token, code, URL or response body is ever part of
a message; the one thing read from a body is a short reason code.
"""

import os
from collections.abc import Mapping

from tq.domain.calendar_errors import SHORT_CODE, CalendarError, SignInRefusedError


def os_reason(error: OSError) -> str:
    """Give the reason of a failed file operation in words.

    Args:
        error: The failure.

    Returns:
        The system's text for its errno, or the error's own text when it has none (so
        never ``os.strerror(0)``, which says "Success").
    """
    return os.strerror(error.errno) if error.errno else str(error)


class GoogleUnreachableError(CalendarError):
    """Google could not be reached: no network, or no answer in time."""

    def __init__(self, timeout_seconds: int, program: str) -> None:
        """Build the cause.

        Args:
            timeout_seconds: The wait that ran out, named in the text.
            program: The program's name.
        """
        super().__init__(
            f"Google could not be reached (no network, or no answer within {timeout_seconds} "
            f"seconds), so {program} is not connected.",
            "check_connection",
        )


class GoogleAnswerError(CalendarError):
    """Google answered with an error that has no row of its own."""

    def __init__(self, status: int, reason: str | None, program: str) -> None:
        """Build the cause.

        Args:
            status: The HTTP status of the answer.
            reason: A short reason code from the body, or ``None``.
            program: The program's name.
        """
        detail = str(status) if reason is None else f"{status}, {reason}"
        super().__init__(
            f"Google answered with an error (HTTP {detail}), so {program} is not connected.",
            "again_later",
        )


class CalendarIdMissingError(CalendarError):
    """Google created the calendar but its answer held no usable calendar ID."""

    def __init__(self, program: str) -> None:
        """Build the cause.

        Args:
            program: The program's name.
        """
        super().__init__(
            f"Google's answer held no calendar ID, so {program} is not connected.", "again_later"
        )


class CalendarApiDisabledError(CalendarError):
    """The Calendar API is not enabled in the user's Google Cloud project."""

    def __init__(self) -> None:
        """Build the cause; it names no program."""
        super().__init__(
            "The Google Calendar API is not enabled in your Google Cloud project.", "enable_api"
        )


class DisconnectRefusedError(CalendarError):
    """Google did not end the sign-in, so the program stays connected."""

    def __init__(self, status: int | None, reason: str | None, program: str) -> None:
        """Build the cause.

        Args:
            status: The HTTP status that refused, or ``None`` when Google was not reached.
            reason: A short reason code from the body, or ``None``.
            program: The program's name.
        """
        if status is None:
            text = f"Google could not be reached, so {program} is still connected."
        elif status >= 500:
            text = (
                f"Google answered with an error (HTTP {status}), so {program} is still connected."
            )
        else:
            detail = str(status) if reason is None else f"{status}, {reason}"
            text = (
                f"Google refused to end the sign-in (HTTP {detail}), "
                f"so {program} is still connected."
            )
        super().__init__(text, "try_later")


class InsecureUrlError(CalendarError):
    """A request was about to go to Google without encryption; only a bug can cause it."""

    def __init__(self, program: str) -> None:
        """Build the cause.

        Args:
            program: The program's name.
        """
        super().__init__(f"{program} refused to send a request to Google without encryption.")


def error_reason(body: Mapping[str, object]) -> str | None:
    """Read the short reason code of a Google error body.

    Args:
        body: The parsed answer; the token endpoint's string ``error`` or the Calendar API's
            ``error.errors[0].reason``.

    Returns:
        The reason when it is 1 to 40 letters or underscores, else ``None`` (free text never
        reaches the terminal).
    """
    error = body.get("error")
    if isinstance(error, Mapping):
        errors = error.get("errors")
        first = errors[0] if isinstance(errors, list) and errors else None
        error = first.get("reason") if isinstance(first, Mapping) else None
    if isinstance(error, str) and SHORT_CODE.fullmatch(error):
        return error
    return None


def google_error(status: int, body: Mapping[str, object], program: str) -> CalendarError:
    """Translate a Google error answer.

    Args:
        status: The HTTP status.
        body: The parsed body, empty when it was no JSON object.
        program: The program's name.

    Returns:
        The refusal to raise.
    """
    reason = error_reason(body)
    if reason == "invalid_grant":
        return SignInRefusedError(
            f"Google refused the sign-in code (invalid_grant), so {program} is not connected.",
            "again",
        )
    if status == 403 and reason == "accessNotConfigured":
        return CalendarApiDisabledError()
    return GoogleAnswerError(status, reason, program)
