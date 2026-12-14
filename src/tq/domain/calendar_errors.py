"""Domain layer: one error class per kind of Google Calendar refusal.

The classes let the command trace tell which step failed without reading the message. Each
takes its cause as ``message`` and, when the user has a next step, a hint name; the command
line turns the hint into a sentence naming a command. No token, code, verifier or client
secret is ever part of a message.
"""

import re
from typing import Literal

from tq.domain.errors import TqError

CalendarHint = Literal[
    "give_client_file",
    "again",
    "again_allow",
    "again_paste",
    "again_later",
    "check_connection",
    "enable_api",
    "set_up_again",
    "try_later",
]

SHORT_CODE = re.compile(r"[A-Za-z_]{1,40}")
"""The one pattern for a short code read from Google's answer; free text never matches."""


class CalendarError(TqError):
    """The base of every calendar refusal below the command line; never raised itself."""

    def __init__(self, message: str, hint: CalendarHint | None = None) -> None:
        """Keep the cause and the name of the hint that follows it.

        Args:
            message: The cause, a whole sentence that names no command or option.
            hint: Which hint sentence the command line appends, or ``None`` for none.
        """
        super().__init__(message)
        self.hint = hint

    def add_hint(self, sentence: str) -> None:
        """Append the hint sentence, so ``str(error)`` is the whole line.

        Args:
            sentence: The sentence the command line built from this error's hint.
        """
        self.args = (f"{self.args[0]} {sentence}",)


class ClientFileError(CalendarError):
    """The client file cannot be used: unreadable, not a Desktop client, or of the wrong shape."""


class NoClientError(CalendarError):
    """No Google client is stored and no client file was given."""


class SignInRefusedError(CalendarError):
    """The sign-in did not give tq access: declined, another sign-in, code or scope refused."""


class SignInTimeoutError(CalendarError):
    """No sign-in arrived within the time limit."""
