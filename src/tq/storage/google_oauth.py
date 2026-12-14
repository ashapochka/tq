"""Storage layer: the token exchange and the revocation of the Google sign-in."""

from dataclasses import dataclass

from tq.domain.calendar_auth import CALENDAR_SCOPE
from tq.domain.calendar_client import OAuthClient
from tq.domain.calendar_errors import SignInRefusedError
from tq.storage.calendar_failures import (
    DisconnectRefusedError,
    GoogleUnreachableError,
    error_reason,
    google_error,
)
from tq.storage.google_http import GoogleHttp

AUTHORIZATION_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
REVOKE_ENDPOINT = "https://oauth2.googleapis.com/revoke"

_ENDED = {"invalid_token", "invalid_grant"}


@dataclass(frozen=True)
class TokenGrant:
    """What the code exchange gave; the access token is never stored."""

    refresh_token: str
    access_token: str


class GoogleSignIn:
    """The calls of the sign-in against Google's token and revoke endpoints."""

    def __init__(
        self,
        http: GoogleHttp,
        token_endpoint: str | None = None,
        revoke_endpoint: str | None = None,
    ) -> None:
        """Keep the client and the endpoints.

        Args:
            http: The HTTP client.
            token_endpoint: The token address; ``None`` takes ``TOKEN_ENDPOINT``.
            revoke_endpoint: The revoke address; ``None`` takes ``REVOKE_ENDPOINT``.
        """
        self._http = http
        self._token_endpoint = TOKEN_ENDPOINT if token_endpoint is None else token_endpoint
        self._revoke_endpoint = REVOKE_ENDPOINT if revoke_endpoint is None else revoke_endpoint

    def exchange_code(
        self, client: OAuthClient, code: str, verifier: str, redirect_uri: str
    ) -> TokenGrant:
        """Exchange the sign-in code for tokens.

        Args:
            client: The Google client.
            code: The code from the redirect.
            verifier: The PKCE verifier of this sign-in.
            redirect_uri: The redirect address the sign-in used.

        Returns:
            The refresh and access tokens.

        Raises:
            SignInRefusedError: Google refused the code, or the grant lacks the calendar scope.
            CalendarError: Any other failure, from ``google_error`` or the network.
        """
        program = self._http.program
        reply = self._http.post_form(
            self._token_endpoint,
            {
                "code": code,
                "code_verifier": verifier,
                "client_id": client.client_id,
                "client_secret": client.client_secret,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        if reply.status != 200:
            raise google_error(reply.status, reply.body, program) from None
        refresh = reply.body.get("refresh_token")
        access = reply.body.get("access_token")
        scope = reply.body.get("scope")
        if not (
            isinstance(refresh, str)
            and isinstance(access, str)
            and isinstance(scope, str)
            and CALENDAR_SCOPE in scope.split()
        ):
            raise SignInRefusedError(
                f"The sign-in did not give {program} access to its calendar, "
                f"so {program} is not connected.",
                "again_allow",
            ) from None
        return TokenGrant(refresh_token=refresh, access_token=access)

    def revoke(self, token: str) -> bool:
        """End the sign-in at Google.

        Args:
            token: The refresh token; it goes in the form body, never in the URL.

        Returns:
            ``True`` when revoked, ``False`` when Google says it had ended already.

        Raises:
            DisconnectRefusedError: Google could not be reached, answered 5xx, or refused.
        """
        program = self._http.program
        try:
            reply = self._http.post_form(self._revoke_endpoint, {"token": token})
        except GoogleUnreachableError:
            raise DisconnectRefusedError(None, None, program) from None
        if reply.status == 200:
            return True
        reason = error_reason(reply.body)
        if reply.status != 400:
            raise DisconnectRefusedError(reply.status, reason, program) from None
        if reason in _ENDED:
            return False
        raise DisconnectRefusedError(400, reason, program) from None
