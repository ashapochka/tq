"""The disconnect service against a fake Google and a real credentials store."""

import os
import urllib.parse
from collections.abc import Iterator
from pathlib import Path

import pytest

from support.configuration import configured_settings
from support.fake_google import FakeGoogle
from tq.domain.calendar_client import OAuthClient
from tq.service.calendar_disconnect import calendar_disconnection, disconnect_calendar
from tq.storage.calendar_credentials import Credentials, CredentialsStore
from tq.storage.calendar_failures import DisconnectRefusedError
from tq.storage.google_http import GoogleHttp
from tq.storage.google_oauth import GoogleSignIn

SETTINGS = configured_settings()
CLIENT = OAuthClient("111111111111-" + "o" * 32 + ".apps.googleusercontent.com", "GOCSPX-old")
CONNECTED = Credentials(client=CLIENT, refresh_token="ref-old", calendar_id="cal-old")
KEPT = Credentials(client=CLIENT, refresh_token=None, calendar_id=None)


@pytest.fixture
def google() -> Iterator[FakeGoogle]:
    with FakeGoogle() as fake:
        yield fake


@pytest.fixture
def store(tmp_path: Path) -> CredentialsStore:
    return CredentialsStore(tmp_path / SETTINGS.calendar_credentials_file, os.getuid())


@pytest.fixture
def sign_in(google: FakeGoogle) -> GoogleSignIn:
    return GoogleSignIn(
        GoogleHttp(2, 4096, "tq"),
        token_endpoint=google.url + "/token",
        revoke_endpoint=google.url + "/revoke",
    )


def test_a_revoked_sign_in_keeps_the_client_and_drops_the_token_and_calendar(
    store: CredentialsStore, sign_in: GoogleSignIn, google: FakeGoogle
) -> None:
    """Rules out deleting the client, or keeping the token or the calendar id."""
    store.write(CONNECTED)
    google.queue(200, "{}")
    assert disconnect_calendar(store, sign_in) == "revoked"
    assert store.read() == KEPT


def test_the_refresh_token_is_revoked_in_the_body(
    store: CredentialsStore, sign_in: GoogleSignIn, google: FakeGoogle
) -> None:
    """Rules out revoking nothing, or another token."""
    store.write(CONNECTED)
    google.queue(200, "{}")
    disconnect_calendar(store, sign_in)
    sent = google.seen[0]
    assert (sent.method, sent.path) == ("POST", "/revoke")
    assert dict(urllib.parse.parse_qsl(sent.body.decode())) == {"token": "ref-old"}


@pytest.mark.parametrize("reason", ["invalid_token", "invalid_grant"])
def test_a_sign_in_that_had_already_ended_is_told_apart_and_cleared_too(
    reason: str, store: CredentialsStore, sign_in: GoogleSignIn, google: FakeGoogle
) -> None:
    """Rules out reporting ``revoked`` for it, or keeping the dead token."""
    store.write(CONNECTED)
    google.queue(400, f'{{"error": "{reason}"}}')
    assert disconnect_calendar(store, sign_in) == "already_ended"
    assert store.read() == KEPT


def test_a_refusal_of_google_passes_through_and_leaves_the_file_as_it_was(
    store: CredentialsStore, sign_in: GoogleSignIn, google: FakeGoogle, tmp_path: Path
) -> None:
    """Rules out clearing the file before Google confirmed, or rewording the refusal."""
    store.write(CONNECTED)
    before = (tmp_path / SETTINGS.calendar_credentials_file).read_bytes()
    google.queue(500, "{}")
    with pytest.raises(DisconnectRefusedError) as caught:
        disconnect_calendar(store, sign_in)
    assert caught.value.hint == "try_later"
    assert (
        str(caught.value) == "Google answered with an error (HTTP 500), so tq is still connected."
    )
    assert (tmp_path / SETTINGS.calendar_credentials_file).read_bytes() == before


def test_no_file_is_not_connected_and_sends_nothing(
    store: CredentialsStore, sign_in: GoogleSignIn, google: FakeGoogle, tmp_path: Path
) -> None:
    """Rules out a request, or a file created, for a user who never connected."""
    assert disconnect_calendar(store, sign_in) == "not_connected"
    assert google.seen == []
    assert not (tmp_path / SETTINGS.calendar_credentials_file).exists()


def test_a_file_without_a_refresh_token_is_not_connected_and_is_left_alone(
    store: CredentialsStore, sign_in: GoogleSignIn, google: FakeGoogle, tmp_path: Path
) -> None:
    """Rules out a second disconnect sending an empty token to Google."""
    store.write(KEPT)
    before = (tmp_path / SETTINGS.calendar_credentials_file).read_bytes()
    assert disconnect_calendar(store, sign_in) == "not_connected"
    assert google.seen == []
    assert (tmp_path / SETTINGS.calendar_credentials_file).read_bytes() == before


def test_the_real_objects_are_built_from_the_settings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rules out a builder that returns something else than a store and a sign-in."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    built_store, built_sign_in = calendar_disconnection(SETTINGS)
    assert isinstance(built_store, CredentialsStore)
    assert isinstance(built_sign_in, GoogleSignIn)
    assert built_store.read() is None
