"""The token exchange and the revocation against a fake Google on loopback (ADR-47, ADR-49)."""

import json
import urllib.parse
from collections.abc import Iterator

import pytest

from support.fake_google import FakeGoogle
from tq.domain.calendar_auth import CALENDAR_SCOPE
from tq.domain.calendar_client import OAuthClient
from tq.domain.calendar_errors import SignInRefusedError
from tq.storage.calendar_failures import DisconnectRefusedError, GoogleUnreachableError
from tq.storage.google_http import GoogleHttp
from tq.storage.google_oauth import (
    AUTHORIZATION_ENDPOINT,
    REVOKE_ENDPOINT,
    TOKEN_ENDPOINT,
    GoogleSignIn,
    TokenGrant,
)

CLIENT = OAuthClient("client-id-" + "1" * 8, "secret-" + "2" * 8)
REDIRECT = "http://127.0.0.1:5555"


@pytest.fixture
def google() -> Iterator[FakeGoogle]:
    with FakeGoogle() as fake:
        yield fake


@pytest.fixture
def sign_in(google: FakeGoogle) -> GoogleSignIn:
    return GoogleSignIn(
        GoogleHttp(timeout_seconds=2, max_bytes=4096, program="tq"),
        token_endpoint=google.url + "/token",
        revoke_endpoint=google.url + "/revoke",
    )


def other_sign_in(google: FakeGoogle) -> GoogleSignIn:
    """A sign-in whose program is not ``tq``."""
    return GoogleSignIn(
        GoogleHttp(timeout_seconds=2, max_bytes=4096, program="other"),
        token_endpoint=google.url + "/token",
        revoke_endpoint=google.url + "/revoke",
    )


def grant_body(scope: str = CALENDAR_SCOPE) -> str:
    return json.dumps({"access_token": "acc-1", "refresh_token": "ref-1", "scope": scope})


def test_the_endpoints_are_google_https_addresses() -> None:
    """Guards the three constants (ADR-47 rule 8) against a typo or a plain http address."""
    assert AUTHORIZATION_ENDPOINT == "https://accounts.google.com/o/oauth2/v2/auth"
    assert TOKEN_ENDPOINT == "https://oauth2.googleapis.com/token"
    assert REVOKE_ENDPOINT == "https://oauth2.googleapis.com/revoke"


def test_the_code_is_exchanged_with_the_verifier_and_the_client(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out a missing verifier, redirect address or client secret in the exchange."""
    google.queue(200, grant_body())
    grant = sign_in.exchange_code(CLIENT, "the-code", "the-verifier", REDIRECT)
    assert grant == TokenGrant(refresh_token="ref-1", access_token="acc-1")
    sent = google.seen[0]
    assert (sent.method, sent.path) == ("POST", "/token")
    assert dict(urllib.parse.parse_qsl(sent.body.decode())) == {
        "code": "the-code",
        "code_verifier": "the-verifier",
        "client_id": CLIENT.client_id,
        "client_secret": CLIENT.client_secret,
        "redirect_uri": REDIRECT,
        "grant_type": "authorization_code",
    }


def test_a_grant_without_the_calendar_scope_is_refused(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out saving a sign-in the user narrowed to other scopes."""
    google.queue(200, grant_body("openid email"))
    with pytest.raises(SignInRefusedError) as caught:
        sign_in.exchange_code(CLIENT, "c", "v", REDIRECT)
    assert str(caught.value) == (
        "The sign-in did not give tq access to its calendar, so tq is not connected."
    )
    assert caught.value.hint == "again_allow"


def test_the_scope_refusal_names_the_program_of_the_client(google: FakeGoogle) -> None:
    """Rules out a hard-coded program name in the scope refusal."""
    google.queue(200, grant_body("openid"))
    with pytest.raises(SignInRefusedError) as caught:
        other_sign_in(google).exchange_code(CLIENT, "c", "v", REDIRECT)
    assert str(caught.value) == (
        "The sign-in did not give other access to its calendar, so other is not connected."
    )


def test_a_scope_list_that_holds_the_calendar_scope_is_accepted(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Passes (boundary guard): the scope may stand among others, space separated."""
    google.queue(200, grant_body(f"openid {CALENDAR_SCOPE}"))
    assert sign_in.exchange_code(CLIENT, "c", "v", REDIRECT).refresh_token == "ref-1"


def test_a_scope_that_only_contains_the_calendar_scope_as_a_part_is_refused(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out a substring test on the scope text."""
    google.queue(200, grant_body(CALENDAR_SCOPE + ".readonly"))
    with pytest.raises(SignInRefusedError):
        sign_in.exchange_code(CLIENT, "c", "v", REDIRECT)


def test_a_refused_code_is_a_refused_sign_in(google: FakeGoogle, sign_in: GoogleSignIn) -> None:
    """Rules out ``invalid_grant`` shown as the generic Google answer."""
    google.queue(400, '{"error": "invalid_grant"}')
    with pytest.raises(SignInRefusedError) as caught:
        sign_in.exchange_code(CLIENT, "c", "v", REDIRECT)
    assert str(caught.value) == (
        "Google refused the sign-in code (invalid_grant), so tq is not connected."
    )
    assert caught.value.hint == "again"


def test_an_unreachable_google_stops_the_exchange(sign_in: GoogleSignIn) -> None:
    """Rules out swallowing a network failure into a grant."""
    dead = GoogleSignIn(
        GoogleHttp(2, 4096, "tq"), token_endpoint="http://127.0.0.1:1/token", revoke_endpoint=None
    )
    with pytest.raises(GoogleUnreachableError):
        dead.exchange_code(CLIENT, "c", "v", REDIRECT)


def test_the_token_is_revoked_in_the_form_body_never_in_the_url(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out a token in the address, which logs and proxies keep."""
    assert sign_in.revoke("the-refresh-token") is True
    sent = google.seen[0]
    assert (sent.method, sent.path) == ("POST", "/revoke")
    assert dict(urllib.parse.parse_qsl(sent.body.decode())) == {"token": "the-refresh-token"}


@pytest.mark.parametrize("code", ["invalid_token", "invalid_grant"])
def test_a_400_that_says_the_token_is_gone_means_already_ended(
    code: str, google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out an error for a sign-in that ended already."""
    google.queue(400, json.dumps({"error": code}))
    assert sign_in.revoke("t") is False


def test_another_400_refuses_the_disconnect_with_its_reason(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out taking any 400 for an ended sign-in (tq would forget a live one)."""
    google.queue(400, '{"error": "invalid_request"}')
    with pytest.raises(DisconnectRefusedError) as caught:
        sign_in.revoke("t")
    assert str(caught.value) == (
        "Google refused to end the sign-in (HTTP 400, invalid_request), so tq is still connected."
    )
    assert caught.value.hint == "try_later"


def test_another_400_without_a_reason_names_the_status_alone(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out a ``None`` written where the reason would stand."""
    google.queue(400, "<html>no</html>")
    with pytest.raises(DisconnectRefusedError) as caught:
        sign_in.revoke("t")
    assert str(caught.value) == (
        "Google refused to end the sign-in (HTTP 400), so tq is still connected."
    )


def test_another_400_names_the_program_of_the_client(google: FakeGoogle) -> None:
    """Rules out a hard-coded program name in the 400 refusal."""
    google.queue(400, '{"error": "invalid_request"}')
    with pytest.raises(DisconnectRefusedError) as caught:
        other_sign_in(google).revoke("t")
    assert str(caught.value) == (
        "Google refused to end the sign-in (HTTP 400, invalid_request), "
        "so other is still connected."
    )


def test_a_server_error_on_revoke_refuses_and_does_not_count_as_ended(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out ``False`` for a 5xx (tq would drop a token Google may still honour)."""
    google.queue(503, "{}")
    with pytest.raises(DisconnectRefusedError) as caught:
        sign_in.revoke("t")
    assert str(caught.value) == (
        "Google answered with an error (HTTP 503), so tq is still connected."
    )
    assert caught.value.hint == "try_later"
    assert caught.value.__cause__ is None
    assert caught.value.__suppress_context__


def test_a_401_on_revoke_refuses_with_its_status_and_reason(
    google: FakeGoogle, sign_in: GoogleSignIn
) -> None:
    """Rules out a 4xx other than 400 taken as revoked or as an ended sign-in (F-06)."""
    google.queue(401, '{"error": "invalid_client"}')
    with pytest.raises(DisconnectRefusedError) as caught:
        sign_in.revoke("t")
    assert str(caught.value) == (
        "Google refused to end the sign-in (HTTP 401, invalid_client), so tq is still connected."
    )
    assert caught.value.hint == "try_later"


def test_an_unreachable_google_on_revoke_refuses_from_none() -> None:
    """Rules out the connect wording (not connected) on a disconnect, and a chained cause."""
    dead = GoogleSignIn(
        GoogleHttp(2, 4096, "other"),
        token_endpoint=None,
        revoke_endpoint="http://127.0.0.1:1/revoke",
    )
    with pytest.raises(DisconnectRefusedError) as caught:
        dead.revoke("t")
    assert str(caught.value) == "Google could not be reached, so other is still connected."
    assert caught.value.hint == "try_later"
    assert caught.value.__cause__ is None
    assert caught.value.__suppress_context__
