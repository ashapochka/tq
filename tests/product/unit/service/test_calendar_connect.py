"""The connect service against a fake Google, a fake listener and a real credentials store."""

import dataclasses
import json
import os
import urllib.parse
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from support.calendar_fakes import FakeClock, FakeListener, Step, Terminal
from support.configuration import configured_settings
from support.fake_google import FakeGoogle
from tq.domain.calendar_auth import CALENDAR_SCOPE, SignInResult, pkce_challenge
from tq.domain.calendar_client import OAuthClient, calendar_description
from tq.domain.calendar_errors import (
    CalendarError,
    ClientFileError,
    NoClientError,
    SignInRefusedError,
    SignInTimeoutError,
)
from tq.domain.settings import Settings
from tq.service.calendar_connect import (
    CalendarConnection,
    ConnectOutcome,
    calendar_connection,
)
from tq.storage.calendar_credentials import (
    Credentials,
    CredentialsDamagedError,
    CredentialsFileError,
    CredentialsStore,
)
from tq.storage.calendar_failures import GoogleAnswerError
from tq.storage.google_calendar import GoogleCalendar
from tq.storage.google_http import GoogleHttp
from tq.storage.google_oauth import AUTHORIZATION_ENDPOINT, GoogleSignIn

SETTINGS = configured_settings()
OLD_CLIENT = OAuthClient(
    "111111111111-" + "o" * 32 + ".apps.googleusercontent.com", "GOCSPX-" + "o" * 24
)
NEW_CLIENT = OAuthClient(
    "222222222222-" + "n" * 32 + ".apps.googleusercontent.com", "GOCSPX-" + "n" * 24
)
STORED = Credentials(client=OLD_CLIENT, refresh_token="ref-old", calendar_id="cal-old")
CODE = Step(SignInResult(kind="code", code="auth-code"))
GRANT = json.dumps({"access_token": "acc-1", "refresh_token": "ref-1", "scope": CALENDAR_SCOPE})
OPENED = "the listener was opened"


@dataclass
class Setup:
    """One connect, wired to fakes."""

    connection: CalendarConnection
    store: CredentialsStore
    google: FakeGoogle
    listener: FakeListener
    path: Path
    client_file: Path
    terminal: Terminal = field(default_factory=Terminal)
    links: list[str] = field(default_factory=list)
    opened: list[str] = field(default_factory=list)
    waits_at_link: list[int] = field(default_factory=list)

    def connect(self, with_file: bool = True) -> ConnectOutcome:
        return self.connection.connect(
            str(self.client_file) if with_file else None,
            self.show_link,
            7,
            self.terminal.read_line,
            self.terminal.ask_again,
        )

    def show_link(self, link: str) -> None:
        self.links.append(link)
        self.waits_at_link.append(len(self.listener.waits))

    def stored(self) -> Credentials | None:
        return self.store.read()

    def requests(self) -> list[str]:
        return [f"{seen.method} {seen.path}" for seen in self.google.seen]

    @property
    def link_query(self) -> dict[str, list[str]]:
        return urllib.parse.parse_qs(urllib.parse.urlsplit(self.links[0]).query)

    def sent_form(self, index: int = 0) -> dict[str, str]:
        return dict(urllib.parse.parse_qsl(self.google.seen[index].body.decode()))


@pytest.fixture
def google() -> Iterator[FakeGoogle]:
    with FakeGoogle() as fake:
        yield fake


@pytest.fixture
def make(google: FakeGoogle, tmp_path: Path):  # type: ignore[no-untyped-def]  # a factory fixture
    def build(
        *steps: Step, settings: Settings = SETTINGS, client: OAuthClient = NEW_CLIENT
    ) -> Setup:
        path = tmp_path / "data" / settings.calendar_credentials_file
        path.parent.mkdir(exist_ok=True)
        store = CredentialsStore(path, os.getuid())
        http = GoogleHttp(2, 4096, settings.command)
        clock = FakeClock()
        listener = FakeListener(clock, *steps)
        counter = iter(range(1, 100))
        client_file = tmp_path / "desktop-client.json"
        client_file.write_text(
            json.dumps(
                {
                    "installed": {
                        "client_id": client.client_id,
                        "client_secret": client.client_secret,
                    }
                }
            )
        )

        def open_listener() -> FakeListener:
            setup.opened.append(OPENED)
            return listener

        setup = Setup(
            connection=CalendarConnection(
                settings,
                store,
                GoogleSignIn(
                    http,
                    token_endpoint=google.url + "/token",
                    revoke_endpoint=google.url + "/revoke",
                ),
                GoogleCalendar(http, api=google.url + "/v3"),
                open_listener,  # type: ignore[arg-type]  # the fake stands in for RedirectListener
                lambda: f"random-text-{next(counter)}",
                clock,
            ),
            store=store,
            google=google,
            listener=listener,
            path=path,
            client_file=client_file,
        )
        return setup

    return build


def refusal_of(setup: Setup, with_file: bool = True) -> CalendarError:
    with pytest.raises(CalendarError) as caught:
        setup.connect(with_file)
    return caught.value


# --- a first connect ----------------------------------------------------------------------


def test_a_first_connect_creates_the_calendar_and_stores_everything(
    make, google: FakeGoogle
) -> None:
    """Rules out a missing refresh token, calendar id or client in the file."""
    setup = make(CODE)
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    assert setup.connect() == ConnectOutcome(reconnected=False, calendar_created=True)
    assert setup.stored() == Credentials(NEW_CLIENT, "ref-1", "cal-new")


def test_the_link_is_shown_before_the_wait_and_carries_the_client_and_this_sign_in(
    make, google: FakeGoogle
) -> None:
    """Rules out a link shown late, or one without the client, the redirect or the challenge."""
    setup = make(CODE)
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    setup.connect()
    assert setup.links[0].startswith(AUTHORIZATION_ENDPOINT + "?")
    assert setup.waits_at_link == [0]
    query = setup.link_query
    assert query["client_id"] == [NEW_CLIENT.client_id]
    assert query["redirect_uri"][0].startswith(f"http://127.0.0.1:{setup.listener.port}")
    assert setup.listener.waits[0].state == query["state"][0]
    assert setup.listener.waits[0].terminal_fd == 7
    assert setup.listener.waits[0].seconds == SETTINGS.calendar_sign_in_seconds


def test_the_code_is_exchanged_with_the_verifier_of_the_link_and_the_same_redirect(
    make, google: FakeGoogle
) -> None:
    """Rules out a verifier that does not match the challenge, or the state used as verifier."""
    setup = make(CODE)
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    setup.connect()
    form = setup.sent_form(0)
    query = setup.link_query
    assert form["code"] == "auth-code"
    assert form["client_id"] == NEW_CLIENT.client_id
    assert form["redirect_uri"] == query["redirect_uri"][0]
    assert pkce_challenge(form["code_verifier"]) == query["code_challenge"][0]
    assert form["code_verifier"] != query["state"][0]


def test_the_calendar_is_created_with_the_program_name_and_description(
    make, google: FakeGoogle
) -> None:
    """Rules out a hard-coded calendar name or description."""
    setup = make(CODE)
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    setup.connect()
    assert setup.requests() == ["POST /token", "POST /v3/calendars"]
    body = json.loads(google.seen[1].body)
    assert (body["summary"], body["description"]) == (
        SETTINGS.command,
        calendar_description(SETTINGS.command),
    )
    assert google.seen[1].headers["authorization"] == "Bearer acc-1"


def test_another_program_name_names_the_calendar_and_the_refusal(make, google: FakeGoogle) -> None:
    """Rules out ``tq`` written into the calendar's name, its description or a cause."""
    other = dataclasses.replace(SETTINGS, command="other")
    setup = make(CODE, settings=other)
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    setup.connect()
    body = json.loads(google.seen[1].body)
    assert (body["summary"], body["description"]) == ("other", calendar_description("other"))
    refused = make(Step(SignInResult(kind="wrong_state")), settings=other)
    assert "other" in str(refusal_of(refused))
    setup.path.unlink()  # the first connect stored a client; the refusal needs a store without one
    assert "tq" not in str(refusal_of(make(settings=other), with_file=False))


def test_a_stored_client_is_used_when_no_file_is_given(make, google: FakeGoogle) -> None:
    """Rules out demanding a client file after a disconnect (client kept, no token)."""
    setup = make(CODE)
    setup.store.write(Credentials(OLD_CLIENT, None, None))
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    outcome = setup.connect(with_file=False)
    assert outcome.calendar_created is True
    assert setup.link_query["client_id"] == [OLD_CLIENT.client_id]
    assert setup.stored() == Credentials(OLD_CLIENT, "ref-1", "cal-new")


def test_the_listener_is_closed_after_a_connect(make, google: FakeGoogle) -> None:
    """Rules out a port left open after a successful sign-in."""
    setup = make(CODE)
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    setup.connect()
    assert setup.listener.closed


def test_the_listener_is_closed_before_the_code_is_exchanged(make, google: FakeGoogle) -> None:
    """Rules out the port open while tq talks to Google (ADR-49 rule 2, C5)."""
    setup = make(CODE)
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    requests_at_close: list[int] = []
    real_close = setup.listener.close

    def close() -> None:
        requests_at_close.append(len(google.seen))
        real_close()

    setup.listener.close = close  # type: ignore[method-assign]  # records when the fake closes
    setup.connect()
    assert requests_at_close[0] == 0


# --- a damaged credentials file (VERIFY round 1, answer 1a) --------------------------------


def damage(setup: Setup, mode: int = 0o600) -> None:
    """Replace the credentials file with text that is not JSON, with ``mode``."""
    setup.path.write_text("this is not json")
    setup.path.chmod(mode)


def test_a_client_file_replaces_a_damaged_credentials_file(make, google: FakeGoogle) -> None:
    """Rules out refusing a damaged file when the user gave a new client (1a)."""
    setup = make(CODE)
    damage(setup)
    google.queue(200, GRANT)
    google.queue(200, '{"id": "cal-new"}')
    assert setup.connect() == ConnectOutcome(reconnected=False, calendar_created=True)
    assert setup.stored() == Credentials(NEW_CLIENT, "ref-1", "cal-new")


def test_a_damaged_credentials_file_without_a_client_file_is_refused(
    make, google: FakeGoogle
) -> None:
    """Rules out replacing a damaged file with no client given (1a)."""
    setup = make(CODE)
    damage(setup)
    error = refusal_of(setup, with_file=False)
    assert isinstance(error, CredentialsDamagedError)
    assert error.hint == "set_up_again"
    assert setup.path.read_text() == "this is not json"
    assert (setup.opened, google.seen) == ([], [])


def test_an_unsafe_credentials_file_is_refused_even_with_a_client_file(
    make, google: FakeGoogle
) -> None:
    """Rules out the damaged-file exception swallowing every credentials refusal (1a)."""
    setup = make(CODE)
    damage(setup, mode=0o644)
    error = refusal_of(setup)
    assert isinstance(error, CredentialsFileError)
    assert not isinstance(error, CredentialsDamagedError)
    assert setup.path.read_text() == "this is not json"
    assert (setup.opened, google.seen) == ([], [])


# --- reconnecting --------------------------------------------------------------------------


def test_a_reconnect_keeps_the_calendar_and_replaces_the_token(make, google: FakeGoogle) -> None:
    """Rules out creating a second calendar, keeping the old token or revoking it."""
    setup = make(CODE)
    setup.store.write(STORED)
    google.queue(200, GRANT)
    google.queue(200, '{"items": []}')
    assert setup.connect(with_file=False) == ConnectOutcome(
        reconnected=True, calendar_created=False
    )
    assert setup.requests() == ["POST /token", "GET /v3/calendars/cal-old/events?maxResults=1"]
    assert setup.stored() == Credentials(OLD_CLIENT, "ref-1", "cal-old")


def test_a_reconnect_that_cannot_reach_the_calendar_creates_a_new_one(
    make, google: FakeGoogle
) -> None:
    """Rules out keeping the id of a calendar Google answers 404 for."""
    setup = make(CODE)
    setup.store.write(STORED)
    google.queue(200, GRANT)
    google.queue(404, '{"error": {"code": 404}}')
    google.queue(200, '{"id": "cal-fresh"}')
    assert setup.connect(with_file=False) == ConnectOutcome(reconnected=True, calendar_created=True)
    assert setup.stored() == Credentials(OLD_CLIENT, "ref-1", "cal-fresh")


def test_a_reconnect_with_a_client_file_replaces_the_client(make, google: FakeGoogle) -> None:
    """Rules out keeping the old client, or signing in with it."""
    setup = make(CODE)
    setup.store.write(STORED)
    google.queue(200, GRANT)
    google.queue(200, '{"items": []}')
    setup.connect()
    assert setup.link_query["client_id"] == [NEW_CLIENT.client_id]
    assert setup.sent_form(0)["client_id"] == NEW_CLIENT.client_id
    assert setup.stored() == Credentials(NEW_CLIENT, "ref-1", "cal-old")


def test_a_failed_check_refuses_the_reconnect_and_keeps_the_file(make, google: FakeGoogle) -> None:
    """Rules out treating a 500 like a gone calendar (a second calendar, a new token saved)."""
    setup = make(CODE)
    setup.store.write(STORED)
    before = setup.path.read_bytes()
    google.queue(200, GRANT)
    google.queue(500, "{}")
    assert isinstance(refusal_of(setup, with_file=False), GoogleAnswerError)
    assert setup.path.read_bytes() == before
    assert setup.listener.closed


# --- refusals ------------------------------------------------------------------------------


def test_no_stored_client_and_no_file_is_refused_with_the_hint_and_sends_nothing(
    make, google: FakeGoogle
) -> None:
    """Rules out opening a listener or asking Google without a client."""
    setup = make(CODE)
    error = refusal_of(setup, with_file=False)
    assert isinstance(error, NoClientError)
    assert str(error) == f"{SETTINGS.command} has no Google client yet."
    assert error.hint == "give_client_file"
    assert setup.opened == []
    assert google.seen == []
    assert setup.stored() is None


def test_a_client_file_that_is_not_a_client_file_is_refused_before_the_listener(
    make, google: FakeGoogle
) -> None:
    """Rules out a sign-in started with a client that is no client."""
    setup = make(CODE)
    setup.client_file.write_text("{}")
    with pytest.raises(ClientFileError):
        setup.connect()
    assert setup.opened == []
    assert google.seen == []


def test_the_time_limit_refuses_with_the_minutes_and_keeps_the_file(
    make, google: FakeGoogle
) -> None:
    """Rules out saving anything, or a limit written in seconds."""
    setup = make(Step(SignInResult(kind="time_up")))
    setup.store.write(STORED)
    before = setup.path.read_bytes()
    error = refusal_of(setup)
    minutes = -(-SETTINGS.calendar_sign_in_seconds // 60)
    unit = "minute" if minutes == 1 else "minutes"
    assert isinstance(error, SignInTimeoutError)
    assert str(error) == (
        f"No sign-in arrived within {minutes} {unit}, so {SETTINGS.command} is not connected."
    )
    assert error.hint == "again"
    assert setup.path.read_bytes() == before
    assert google.seen == []
    assert setup.listener.closed


@pytest.mark.parametrize(
    ("seconds", "text"),
    [
        pytest.param(60, "1 minute", id="exactly one minute"),
        pytest.param(61, "2 minutes", id="rounded up"),
        pytest.param(300, "5 minutes", id="five minutes"),
    ],
)
def test_the_limit_is_told_in_minutes_rounded_up(seconds: int, text: str, make) -> None:
    """Rules out rounding down or a plural for one minute."""
    settings = dataclasses.replace(SETTINGS, calendar_sign_in_seconds=seconds)
    setup = make(Step(SignInResult(kind="time_up")), settings=settings)
    assert f"within {text}," in str(refusal_of(setup))


@pytest.mark.parametrize(
    ("result", "text", "hint"),
    [
        pytest.param(
            SignInResult(kind="refused", error="access_denied"),
            "The sign-in was declined, so tq is not connected.",
            "again_allow",
            id="declined",
        ),
        pytest.param(
            SignInResult(kind="refused", error="server_error"),
            "The sign-in failed (server_error), so tq is not connected.",
            "again",
            id="another error value",
        ),
        pytest.param(
            SignInResult(kind="refused", error="Not a Code!"),
            "The sign-in failed, so tq is not connected.",
            "again",
            id="an error value that is not a short code",
        ),
        pytest.param(
            SignInResult(kind="wrong_state"),
            "That address comes from another sign-in, so tq is not connected.",
            "again_paste",
            id="address of another sign-in",
        ),
    ],
)
def test_a_refused_sign_in_gives_its_cause_and_hint_and_changes_nothing(
    result: SignInResult, text: str, hint: str, make, google: FakeGoogle
) -> None:
    """Rules out a neighbour's cause or hint, a saved file, or a request sent to Google."""
    setup = make(Step(result))
    setup.store.write(STORED)
    before = setup.path.read_bytes()
    error = refusal_of(setup)
    assert isinstance(error, SignInRefusedError)
    assert (str(error), error.hint) == (text, hint)
    assert setup.path.read_bytes() == before
    assert google.seen == []
    assert setup.listener.closed


def test_a_refused_code_passes_through_and_changes_nothing(make, google: FakeGoogle) -> None:
    """Rules out saving anything after Google refused the code."""
    setup = make(CODE)
    setup.store.write(STORED)
    before = setup.path.read_bytes()
    google.queue(400, '{"error": "invalid_grant"}')
    error = refusal_of(setup)
    assert isinstance(error, SignInRefusedError)
    assert error.hint == "again"
    assert setup.path.read_bytes() == before
    assert setup.listener.closed


def test_the_file_is_written_last_so_a_failed_calendar_leaves_none(
    make, google: FakeGoogle
) -> None:
    """Rules out saving the token before the calendar exists."""
    setup = make(CODE)
    google.queue(200, GRANT)
    google.queue(500, "{}")
    assert isinstance(refusal_of(setup), GoogleAnswerError)
    assert setup.stored() is None
    assert not setup.path.exists()


# --- the real objects ----------------------------------------------------------------------


def test_the_real_connection_is_built_from_the_settings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rules out a builder that returns something else than the connection."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert isinstance(calendar_connection(SETTINGS), CalendarConnection)
