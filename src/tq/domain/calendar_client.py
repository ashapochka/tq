"""Domain layer: the shape check of a parsed Google OAuth client file, and what connect did."""

import math
import re
from dataclasses import dataclass
from typing import Literal

from tq.domain.calendar_errors import ClientFileError

DisconnectOutcome = Literal["not_connected", "revoked", "already_ended"]
"""What ``disconnect`` found: nothing to end, a sign-in revoked, or one that had ended already."""


@dataclass(frozen=True)
class ConnectOutcome:
    """What a connect did.

    Attributes:
        reconnected: There was a calendar from an earlier connect.
        calendar_created: A new calendar was created (not the earlier one kept).
    """

    reconnected: bool
    calendar_created: bool


_CLIENT_ID = re.compile(r"[0-9]{6,}-[a-z0-9]{20,}\.apps\.googleusercontent\.com")
_CLIENT_SECRET = re.compile(r"GOCSPX-[A-Za-z0-9_-]{20,}")

_NOT_GOOGLE = (
    "The client file is not a Google OAuth client file. "
    "Download the client's JSON from the Google Cloud console."
)
_WEB = (
    "The client file is for a web application; "
    "create a client of type Desktop app in the Google Cloud console."
)
_SERVICE_ACCOUNT = (
    "The client file holds a service account key, not an OAuth client; "
    "create a client of type Desktop app in the Google Cloud console."
)
_SHAPE = (
    "The client file's client ID or secret does not look like Google's; "
    "download the client's JSON again."
)


@dataclass(frozen=True)
class OAuthClient:
    """The OAuth client tq signs in with.

    Attributes:
        client_id: Google's client ID.
        client_secret: Google's client secret; never written to a message.
    """

    client_id: str
    client_secret: str


def sign_in_minutes(seconds: int) -> str:
    """Write the sign-in time limit in minutes, rounded up.

    Args:
        seconds: The time limit in seconds.

    Returns:
        ``"1 minute"`` or ``"N minutes"``.
    """
    minutes = math.ceil(seconds / 60)
    return f"{minutes} {'minute' if minutes == 1 else 'minutes'}"


def calendar_description(program: str) -> str:
    """Build the description of the calendar tq fills.

    Args:
        program: The program's name, from the settings.

    Returns:
        The sentence Google shows as the calendar's description.
    """
    return (
        f"Filled by {program} from your tasks. Edits made here are overwritten, "
        "and deleting this calendar removes the tasks from Google."
    )


def check_client_object(parsed: object) -> OAuthClient:
    """Check the parsed JSON of a Google client file and keep the ID and the secret.

    Args:
        parsed: What the JSON of the client file parsed to.

    Returns:
        The client's ID and secret; nothing else of the file is kept.

    Raises:
        ClientFileError: If the file is not a Desktop client's, or the ID or secret has the
            wrong shape.
    """
    if not isinstance(parsed, dict):
        raise ClientFileError(_NOT_GOOGLE)
    if parsed.get("type") == "service_account":
        raise ClientFileError(_SERVICE_ACCOUNT)
    installed = parsed.get("installed")
    if not isinstance(installed, dict):
        raise ClientFileError(_WEB if isinstance(parsed.get("web"), dict) else _NOT_GOOGLE)
    client_id = installed.get("client_id")
    client_secret = installed.get("client_secret")
    if not (
        isinstance(client_id, str)
        and isinstance(client_secret, str)
        and _CLIENT_ID.fullmatch(client_id)
        and _CLIENT_SECRET.fullmatch(client_secret)
    ):
        raise ClientFileError(_SHAPE)
    return OAuthClient(client_id, client_secret)
