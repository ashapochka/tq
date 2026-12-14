"""Domain layer: the pure parts of the Google sign-in (PKCE, the link, the redirect reader)."""

import base64
import hashlib
from dataclasses import dataclass
from typing import Literal
from urllib.parse import parse_qs, urlencode, urlsplit

CALENDAR_SCOPE = "https://www.googleapis.com/auth/calendar.app.created"
"""The one permission asked for: access to the calendars this program created itself."""

SignInKind = Literal["code", "refused", "wrong_state", "unusable", "terminal_line", "time_up"]


@dataclass(frozen=True)
class SignInResult:
    """What waiting for the sign-in ended with.

    Attributes:
        kind: How it ended.
        code: The authorization code, only for ``code`` and ``terminal_line``.
        error: Google's ``error`` value, only for ``refused``.
    """

    kind: SignInKind
    code: str = ""
    error: str = ""


def pkce_challenge(verifier: str) -> str:
    """Give the S256 challenge of a PKCE verifier (RFC 7636).

    Args:
        verifier: The random verifier.

    Returns:
        Its SHA-256 digest, base64url without padding.
    """
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def authorization_url(
    endpoint: str, client_id: str, redirect_uri: str, state: str, challenge: str
) -> str:
    """Build the link the user opens to sign in.

    Args:
        endpoint: Google's authorization endpoint.
        client_id: The OAuth client's ID.
        redirect_uri: Where Google sends the browser back to.
        state: The random value of this sign-in.
        challenge: The PKCE challenge.

    Returns:
        The whole link, with every value percent-encoded.
    """
    query = urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": CALENDAR_SCOPE,
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
    )
    return f"{endpoint}?{query}"


def read_redirect_target(target: str, state: str) -> SignInResult:
    """Read a request target or a pasted whole address of the redirect.

    Args:
        target: ``/?state=...&code=...`` as a browser sent it, or the address pasted.
        state: The state of this sign-in.

    Returns:
        ``code`` or ``refused`` when the state matches and Google's answer is there,
        ``wrong_state`` when the state differs (its code is dropped), else ``unusable``.
    """
    query = parse_qs(urlsplit(target.strip()).query)
    given = query.get("state", [""])[0]
    code = query.get("code", [""])[0]
    error = query.get("error", [""])[0]
    if given == "" or (code == "" and error == ""):
        return SignInResult(kind="unusable")
    if given != state:
        return SignInResult(kind="wrong_state")
    if error:
        return SignInResult(kind="refused", error=error)
    return SignInResult(kind="code", code=code)
