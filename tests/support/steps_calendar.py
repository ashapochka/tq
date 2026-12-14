"""Gherkin steps for ``calendar connect`` and ``calendar disconnect``.

Google is a local fake server; the endpoint constants of the storage modules point at it. The
loopback listener is the real one, wrapped so that a script plays the browser and the user.
Every secret and token is built here at run time; no file named like Google's is committed.
"""

from __future__ import annotations

import json
import os
import shlex
import socket
import stat
import urllib.parse
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import pytest
from pytest_bdd import given, parsers, then, when

from support.calendar_fakes import PastedInput, ScriptedListener, SignInScript
from support.fake_google import FakeGoogle
from support.world import World
from tq.domain.calendar_auth import CALENDAR_SCOPE
from tq.domain.calendar_client import OAuthClient
from tq.service import calendar_connect
from tq.storage import google_calendar, google_oauth
from tq.storage.calendar_credentials import Credentials, CredentialsStore
from tq.storage.calendar_redirect import RedirectListener

AUTHORIZATION = "https://accounts.google.com/o/oauth2/v2/auth?"
PROMPT = (
    "Waiting for the sign-in (up to 5 minutes). If the browser then shows an error page, "
    "paste the address from its address bar here: "
)
SENDS = (
    "tq will later send the titles and due times of your open tasks to a Google calendar named "
    '"tq"; edits made there will be overwritten.'
)
OPEN_LINK = "Open this link in your browser and sign in:"
DISCONNECTED = "Disconnected from Google Calendar."
KEPT = (
    'The calendar "tq" stays in Google with its events; delete it there to remove the task titles.',
    "tq kept your Google client, so tq calendar connect needs no client file next time.",
)

OLD_CLIENT = OAuthClient(
    "111111111111-" + "o" * 32 + ".apps.googleusercontent.com", "GOCSPX-" + "o" * 24
)
NEW_CLIENT = OAuthClient(
    "222222222222-" + "n" * 32 + ".apps.googleusercontent.com", "GOCSPX-" + "n" * 24
)
SECRET_CLIENT = OAuthClient(
    "333333333333-" + "s" * 32 + ".apps.googleusercontent.com", "GOCSPX-" + "s" * 28
)
OLD_REFRESH = "old-refresh-" + "q" * 16
NEW_REFRESH = "new-refresh-" + "r" * 24
BROWSER_CODE = "browser-code"
PASTED_CODE = "pasted-code"
OTHER_CODE = "other-code"
DESCRIPTION = "Malformed auth code with a long description"
PASTED_ADDRESS = f"http://127.0.0.1:<port>/?state=<state>&code={PASTED_CODE}&scope={CALENDAR_SCOPE}"
BROWSER_REDIRECT = f"/?code={BROWSER_CODE}&scope={CALENDAR_SCOPE}&state=<state>"
OTHER_REDIRECT = f"/?state=other-state&code={OTHER_CODE}"
SIZE_LIMIT_PLUS_ONE = 65537


def grant(scope: str = CALENDAR_SCOPE) -> str:
    """A token answer of the fake Google."""
    return json.dumps({"access_token": "acc-1", "refresh_token": NEW_REFRESH, "scope": scope})


def closed_loopback_url() -> str:
    """An address on this machine where nothing listens."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return f"http://127.0.0.1:{probe.getsockname()[1]}"


@dataclass
class Calendar:
    """One scenario's fake Google, scripted browser, files and records."""

    world: World
    google: FakeGoogle
    script: SignInScript
    downloads: Path
    credentials_path: Path
    client_path: Path | None = None
    decoy: FakeGoogle | None = None
    before: tuple[bytes, int] | None = None
    other_file: Path | None = None
    other_before: bytes = b""
    errors: list[str] = field(default_factory=list)
    pastes: list[PastedInput] = field(default_factory=list)

    def store(self, credentials: Credentials, mode: int = 0o600) -> None:
        """Write the credentials file with a mode and remember how it was."""
        self.credentials_path.parent.mkdir(parents=True, exist_ok=True)
        CredentialsStore(self.credentials_path, os.getuid()).write(credentials)
        self.credentials_path.chmod(mode)
        self.remember()

    def remember(self) -> None:
        """Keep the credentials file as it is now, to show it unchanged later."""
        path = self.credentials_path
        self.before = (
            (path.read_bytes(), stat.S_IMODE(path.stat().st_mode)) if path.exists() else None
        )

    def stored(self) -> Credentials | None:
        """Read the credentials file back through the real store."""
        return CredentialsStore(self.credentials_path, os.getuid()).read()

    def write_client_file(self, content: object, name: str = "desktop-client.json") -> Path:
        """Write a client file under a neutral name in the scenario's downloads folder."""
        self.downloads.mkdir(parents=True, exist_ok=True)
        path = self.downloads / name
        text = content if isinstance(content, str) else json.dumps(content)
        path.write_text(text, encoding="utf-8")
        self.client_path = path
        return path

    def outputs(self) -> list[str]:
        """Everything printed by the commands of the scenario."""
        return [*self.world.outputs, *self.errors]

    def tokens(self) -> dict[str, list[str]]:
        """The form of the one token request the fake Google got."""
        sent = self.google.requests_to("POST", "/token")
        assert len(sent) == 1, sent
        return urllib.parse.parse_qs(sent[0].body.decode())

    def link(self) -> str:
        """The sign-in link, the third line of standard output."""
        return self.world.stdout.splitlines()[2]


def installed(client: OAuthClient, **extra: object) -> dict[str, object]:
    """The body of a Google desktop client file."""
    return {
        "installed": {"client_id": client.client_id, "client_secret": client.client_secret, **extra}
    }


@pytest.fixture
def calendar(world: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Calendar]:
    """A fake Google, the endpoints pointed at it, and the listener scripted."""
    real_listener = RedirectListener
    script = SignInScript()
    with FakeGoogle() as google:
        google.route("POST", "/token", 200, grant())
        google.route("POST", "/calendar/v3/calendars", 200, json.dumps({"id": "cal-new"}))
        google.route("GET", "/calendar/v3/calendars/", 200, "{}")
        google.route("POST", "/revoke", 200, "{}")
        monkeypatch.setattr(google_oauth, "TOKEN_ENDPOINT", google.url + "/token")
        monkeypatch.setattr(google_oauth, "REVOKE_ENDPOINT", google.url + "/revoke")
        monkeypatch.setattr(google_calendar, "CALENDAR_API", google.url + "/calendar/v3")

        def scripted(max_read_bytes: int, timeout_seconds: int, program: str) -> ScriptedListener:
            return ScriptedListener(real_listener(max_read_bytes, timeout_seconds, program), script)

        monkeypatch.setattr(calendar_connect, "RedirectListener", scripted)
        settings = world.settings
        path = world.data_home / settings.data_directory / settings.calendar_credentials_file
        scenario = Calendar(world, google, script, tmp_path / "downloads", path)
        yield scenario
        for pasted in scenario.pastes:
            pasted.close()
        if scenario.decoy is not None:
            scenario.decoy.__exit__(None, None, None)


# --- Given: the credentials file --------------------------------------------------


@given(parsers.re(r"no (?:Google Calendar )?credentials file exists$"))
def _given_no_file(calendar: Calendar) -> None:
    assert not calendar.credentials_path.exists()


@given(parsers.re(r"a stored client$"))
@given(parsers.re(r"the credentials file holds a client and no refresh token$"))
def _given_stored_client(calendar: Calendar) -> None:
    calendar.store(Credentials(OLD_CLIENT, None, None))


@given(
    parsers.re(
        r"the credentials file holds a client, a refresh token and a calendar ID"
        r"(?:, with the permissions `(?P<mode>\d+)`)?$"
    )
)
def _given_connected(calendar: Calendar, mode: str | None) -> None:
    calendar.store(Credentials(OLD_CLIENT, OLD_REFRESH, "cal-old"), int(mode or "600", 8))


@given(parsers.re(r"the credentials file exists with the permissions `(?P<mode>\d+)`$"))
def _given_mode(calendar: Calendar, mode: str) -> None:
    calendar.store(Credentials(OLD_CLIENT, OLD_REFRESH, "cal-old"), int(mode, 8))


@given(
    parsers.re(
        r"the credentials file exists with the permissions `600` and belongs to a user other "
        r"than the one running tq$"
    )
)
def _given_other_owner(calendar: Calendar, monkeypatch: pytest.MonkeyPatch) -> None:
    calendar.store(Credentials(OLD_CLIENT, OLD_REFRESH, "cal-old"))
    path = calendar.credentials_path
    monkeypatch.setattr(
        calendar_connect,
        "credentials_store",
        lambda settings: CredentialsStore(path, os.getuid() + 1),
    )


@given(parsers.re(r"the credentials file is a symbolic link to another file$"))
def _given_symlink(calendar: Calendar) -> None:
    other = calendar.downloads / "other-credentials.json"
    other.parent.mkdir(parents=True, exist_ok=True)
    CredentialsStore(other, os.getuid()).write(Credentials(OLD_CLIENT, OLD_REFRESH, "cal-old"))
    calendar.credentials_path.parent.mkdir(parents=True, exist_ok=True)
    calendar.credentials_path.symlink_to(other)
    calendar.other_file, calendar.other_before = other, other.read_bytes()


@given(
    parsers.re(
        r"the credentials file, with the permissions `600`, holds text that is not the "
        r"expected JSON$"
    )
)
def _given_damaged(calendar: Calendar) -> None:
    calendar.credentials_path.parent.mkdir(parents=True, exist_ok=True)
    calendar.credentials_path.write_text("this is not the expected JSON", encoding="utf-8")
    calendar.credentials_path.chmod(0o600)
    calendar.remember()


@given(parsers.re(r"the user has run `tq calendar disconnect` while connected$"))
def _given_disconnected(calendar: Calendar) -> None:
    calendar.store(Credentials(OLD_CLIENT, OLD_REFRESH, "cal-old"))
    assert calendar.world.run(["calendar", "disconnect"]) == 0, calendar.world.stderr
    calendar.remember()


# --- Given: the client file -------------------------------------------------------


@given(
    parsers.re(r"the file `desktop-client.json` is a Google client file for a desktop application$")
)
def _given_client_file(calendar: Calendar) -> None:
    calendar.write_client_file(installed(NEW_CLIENT))


@given(parsers.re(r"the file `desktop-client.json` holds a `web` entry in place of `installed`$"))
def _given_web(calendar: Calendar) -> None:
    calendar.write_client_file({"web": installed(NEW_CLIENT)["installed"]})


@given(parsers.re(r"the file `desktop-client.json` holds a service account key$"))
def _given_service_account(calendar: Calendar) -> None:
    calendar.write_client_file(
        {"type": "service_account", "client_email": "svc@example.invalid", "private_key": "x" * 20}
    )


@given(
    parsers.re(
        r"the file `desktop-client.json` holds a different client of the same Google Cloud "
        r"project$"
    )
)
def _given_different_client(calendar: Calendar) -> None:
    calendar.write_client_file(installed(NEW_CLIENT, project_id="the-same-project"))


@given(parsers.re(r"the file `desktop-client.json` is text that is not JSON$"))
def _given_not_json(calendar: Calendar) -> None:
    calendar.write_client_file("this is not JSON at all")


@given(parsers.re(r"the file `desktop-client.json` is a JSON file of 65537 bytes$"))
def _given_too_large(calendar: Calendar) -> None:
    empty = json.dumps(installed(NEW_CLIENT, padding=""))
    text = json.dumps(installed(NEW_CLIENT, padding="p" * (SIZE_LIMIT_PLUS_ONE - len(empty))))
    assert len(text.encode()) == SIZE_LIMIT_PLUS_ONE
    calendar.write_client_file(text)


@given(parsers.re(r"the file `desktop-client.json` is a JSON object with no installed entry$"))
def _given_no_installed(calendar: Calendar) -> None:
    calendar.write_client_file({"project": {"project_id": "p"}})


@given(
    parsers.re(
        r"the file `desktop-client.json` is a JSON file whose client ID and secret are not "
        r"shaped like Google's$"
    )
)
def _given_bad_shape(calendar: Calendar) -> None:
    calendar.write_client_file(installed(OAuthClient("not-an-id", "not-a-secret")))


@given(parsers.re(r"the path `missing-client.json` names no file$"))
def _given_missing(calendar: Calendar) -> None:
    calendar.downloads.mkdir(parents=True, exist_ok=True)
    calendar.client_path = calendar.downloads / "missing-client.json"


@given(parsers.re(r"the path names a folder$"))
def _given_folder(calendar: Calendar) -> None:
    calendar.client_path = calendar.downloads / "a-folder"
    calendar.client_path.mkdir(parents=True)


@given(parsers.re(r"`desktop-client-link.json` is a symbolic link to a valid client file$"))
def _given_client_link(calendar: Calendar) -> None:
    target = calendar.write_client_file(installed(NEW_CLIENT), "desktop-client.json")
    link = calendar.downloads / "desktop-client-link.json"
    link.symlink_to(target)
    calendar.client_path = link


@given(
    parsers.re(
        r"the client file's `installed` object names its own `auth_uri`, `token_uri` and "
        r"`redirect_uris` pointing at another fake Google's address$"
    )
)
def _given_own_addresses(calendar: Calendar) -> None:
    decoy = FakeGoogle()
    decoy.__enter__()
    calendar.decoy = decoy
    calendar.write_client_file(
        installed(
            NEW_CLIENT,
            auth_uri=decoy.url + "/auth",
            token_uri=decoy.url + "/token",
            redirect_uris=[decoy.url],
        )
    )


@given(
    parsers.re(
        r"a client file whose secret is a fake `GOCSPX-` value built at run time, and the fake "
        r"Google issues a fake refresh token and checks a fake code and verifier$"
    )
)
def _given_secret_client(calendar: Calendar) -> None:
    calendar.write_client_file(installed(SECRET_CLIENT))


# --- Given: Google and the browser ------------------------------------------------


@given(parsers.re(r"the fake Google accepts the sign-in code$"))
@given(parsers.re(r"the fake Google can list events of that calendar$"))
@given(parsers.re(r"the fake Google confirms a revocation$"))
@given(parsers.re(r"no redirect and no pasted line have arrived$"))
def _given_defaults(calendar: Calendar) -> None:
    """The fake Google's default answers are the ones the step names."""


@given(parsers.re(r"the fake Google answers the code with `invalid_grant` and a description text$"))
def _given_refused_code(calendar: Calendar) -> None:
    body = json.dumps({"error": "invalid_grant", "error_description": DESCRIPTION})
    calendar.google.route("POST", "/token", 400, body)


@given(parsers.re(r"the fake Google answers the code exchange with status (?P<status>\d+)$"))
def _given_exchange_status(calendar: Calendar, status: str) -> None:
    calendar.google.route("POST", "/token", int(status), "{}")


@given(parsers.re(r"the fake Google's token answer lacks the scope `[^`]+`$"))
def _given_no_scope(calendar: Calendar) -> None:
    calendar.google.route(
        "POST", "/token", 200, grant("https://www.googleapis.com/auth/userinfo.email")
    )


@given(
    parsers.re(
        r"the fake Google answers the calendar creation with status 403 and the reason "
        r"`accessNotConfigured`$"
    )
)
def _given_api_disabled(calendar: Calendar) -> None:
    body = json.dumps({"error": {"code": 403, "errors": [{"reason": "accessNotConfigured"}]}})
    calendar.google.route("POST", "/calendar/v3/calendars", 403, body)


@given(
    parsers.re(r"the fake Google answers the check of that calendar with status (?P<status>\d+)$")
)
def _given_check_status(calendar: Calendar, status: str) -> None:
    calendar.google.route("GET", "/calendar/v3/calendars/", int(status), "{}")


@given(
    parsers.re(
        r"the fake Google answers the revocation with status 400 and the error "
        r"`(?P<error>[a-z_]+)`$"
    )
)
def _given_revocation_error(calendar: Calendar, error: str) -> None:
    calendar.google.route("POST", "/revoke", 400, json.dumps({"error": error}))


@given(parsers.re(r"Google cannot be reached(?: when tq exchanges the sign-in code)?$"))
def _given_unreachable(calendar: Calendar, monkeypatch: pytest.MonkeyPatch) -> None:
    closed = closed_loopback_url()
    monkeypatch.setattr(google_oauth, "TOKEN_ENDPOINT", closed + "/token")
    monkeypatch.setattr(google_oauth, "REVOKE_ENDPOINT", closed + "/revoke")
    monkeypatch.setattr(google_calendar, "CALENDAR_API", closed + "/calendar/v3")


@given(
    parsers.re(
        r"the browser's redirect with the right state and a pasted address with a different "
        r"code are both ready when the wait begins$"
    )
)
def _given_tie(calendar: Calendar) -> None:
    calendar.script.requests = [BROWSER_REDIRECT]
    calendar.script.pasted = [PASTED_ADDRESS]


@given(
    parsers.re(
        r"a request to the listener with a state that is not this sign-in's arrives before the "
        r"right one$"
    )
)
def _given_other_request(calendar: Calendar) -> None:
    calendar.script.requests = [OTHER_REDIRECT, BROWSER_REDIRECT]


@given(parsers.re(r"no redirect and no pasted line arrive within the sign-in time limit$"))
def _given_time_up(calendar: Calendar) -> None:
    calendar.script.ending = "time_up"


# --- When ---------------------------------------------------------------------------


def _connect(
    calendar: Calendar,
    command: str,
    *,
    requests: tuple[str, ...] = (),
    pasted: tuple[str, ...] = (),
    ending: Literal["time_up", "interrupt"] | None = None,
) -> None:
    script = calendar.script
    script.requests.extend(requests)
    script.pasted.extend(pasted)
    if ending is not None:
        script.ending = ending
    if not script.requests and not script.pasted and script.ending == "answer":
        script.ending = "time_up"  # nothing arrives; the real wait must not last 5 minutes
    words = shlex.split(command.replace("<client file>", shlex.quote(str(calendar.client_path))))
    stdin = PastedInput(script)
    calendar.pastes.append(stdin)
    calendar.world.run(words[1:], stdin=stdin)
    calendar.errors.append(calendar.world.stderr)


_CONNECT = r"the user runs `(?P<command>tq calendar connect[^`]*)`"


@when(parsers.re(_CONNECT + r" and the sign-in arrives$"))
def _when_arrives(calendar: Calendar, command: str) -> None:
    _connect(calendar, command, requests=(BROWSER_REDIRECT,))


@when(parsers.re(_CONNECT + r" and the wait goes as scripted$"))
def _when_scripted(calendar: Calendar, command: str) -> None:
    _connect(calendar, command)


@when(
    parsers.re(
        _CONNECT + r" and the browser's redirect `(?P<target>[^`]+)` arrives with the right state$"
    )
)
def _when_redirect(calendar: Calendar, command: str, target: str) -> None:
    _connect(calendar, command, requests=(target,))


@when(
    parsers.re(
        _CONNECT + r" and the browser's redirect with the right state carries `(?P<query>[^`]+)`$"
    )
)
def _when_redirect_carries(calendar: Calendar, command: str, query: str) -> None:
    _connect(calendar, command, requests=(f"/?{query}&state=<state>",))


@when(
    parsers.re(
        _CONNECT + r" and pastes the line `(?P<line>[^`]+)`, and then pastes the address with "
        r"the right state and a code$"
    )
)
def _when_pastes_line_then_address(calendar: Calendar, command: str, line: str) -> None:
    _connect(calendar, command, pasted=(line, PASTED_ADDRESS))


@when(parsers.re(_CONNECT + r" and pastes the address `(?P<address>[^`]+)` with the right state$"))
def _when_pastes_address(calendar: Calendar, command: str, address: str) -> None:
    _connect(calendar, command, pasted=(address,))


@when(parsers.re(_CONNECT + r" and pastes an address whose state is not this sign-in's$"))
def _when_pastes_other_state(calendar: Calendar, command: str) -> None:
    address = f"http://127.0.0.1:<port>/?state=other-state&code={OTHER_CODE}"
    _connect(calendar, command, pasted=(address,))


@when(parsers.re(_CONNECT + r" and presses Ctrl-C during the wait$"))
def _when_ctrl_c(calendar: Calendar, command: str) -> None:
    _connect(calendar, command, ending="interrupt")


@when(
    parsers.re(
        _CONNECT + r", completes the sign-in, and then runs `(?P<second>tq calendar disconnect)`$"
    )
)
def _when_connect_then_disconnect(calendar: Calendar, command: str, second: str) -> None:
    _connect(calendar, command, requests=(BROWSER_REDIRECT,))
    assert calendar.world.exit_code == 0, calendar.world.stderr
    calendar.world.run(shlex.split(second)[1:])
    calendar.errors.append(calendar.world.stderr)


# --- Then: the output ---------------------------------------------------------------


def _lines(world: World) -> list[str]:
    return world.stdout.splitlines()


def _quoted(text: str) -> list[str]:
    return [part for part in text.split("`") if part not in ("", ", then ", ", ")]


@then(parsers.re(r"the command exits with status (?P<code>[1-9]\d*)$"))
def _then_exit(calendar: Calendar, code: str) -> None:
    assert calendar.world.exit_code == int(code), calendar.world.stderr


@then(
    parsers.re(
        r"standard output is the three lines of the sign-in message, then `(?P<first>[^`]+)`, "
        r"then `(?P<second>[^`]+)`$"
    )
)
def _then_sign_in_message(calendar: Calendar, first: str, second: str) -> None:
    lines = _lines(calendar.world)
    assert lines[:2] == [SENDS, OPEN_LINK], lines
    assert lines[2].startswith(AUTHORIZATION), lines
    assert lines[3:] == [first, second], lines


@then(parsers.re(r"standard output is (?P<quoted>`[^`]+`(?:, then `[^`]+`)*)$"))
def _then_stdout_is(calendar: Calendar, quoted: str) -> None:
    assert calendar.world.stdout == "".join(f"{line}\n" for line in _quoted(quoted))


@then(parsers.re(r"standard output ends with the line `(?P<line>[^`]+)`$"))
def _then_stdout_ends_with_line(calendar: Calendar, line: str) -> None:
    assert _lines(calendar.world)[-1:] == [line], calendar.world.stdout


@then(parsers.re(r"standard output ends with the lines `(?P<one>[^`]+)` and `(?P<two>[^`]+)`$"))
def _then_stdout_ends_with_lines(calendar: Calendar, one: str, two: str) -> None:
    assert _lines(calendar.world)[-2:] == [one, two], calendar.world.stdout


@then(
    parsers.re(
        r"standard output starts with `(?P<first>[^`]+)` and then the two lines of the revoked "
        r"case$"
    )
)
def _then_stdout_already_ended(calendar: Calendar, first: str) -> None:
    assert _lines(calendar.world) == [first, *KEPT], calendar.world.stdout


@then(parsers.re(r"standard output ends with the disconnect's three lines$"))
def _then_stdout_disconnect(calendar: Calendar) -> None:
    assert _lines(calendar.world)[-3:] == [DISCONNECTED, *KEPT], calendar.world.stdout


@then(parsers.re(r"standard error is `(?P<line>[^`]+)`$"))
def _then_stderr_is(calendar: Calendar, line: str) -> None:
    """The line ends standard error; at most the waiting prompt comes before it."""
    path = str(calendar.credentials_path)
    line = line.replace("credentials file <path>", f"credentials file {path}")
    line = line.replace("chmod 600 <path>", f"chmod 600 {path}")
    stderr = calendar.world.stderr
    assert stderr.endswith(line + "\n"), stderr
    assert stderr.removesuffix(line + "\n") in ("", PROMPT + "\n"), stderr


@then(parsers.re(r"the last line of standard error is `(?P<line>[^`]+)`$"))
def _then_stderr_last_line(calendar: Calendar, line: str) -> None:
    """The last line of standard error is exactly the line (a hint may end it, no more)."""
    assert calendar.world.stderr.splitlines()[-1:] == [line], calendar.world.stderr


@then(parsers.re(r"standard output ends with the line `(?P<one>[^`]+)`, then `(?P<two>[^`]+)`$"))
def _then_stdout_ends_with_line_then(calendar: Calendar, one: str, two: str) -> None:
    assert _lines(calendar.world)[-2:] == [one, two], calendar.world.stdout


@then(
    parsers.re(
        r"the credentials file holds the new client, a refresh token and a calendar ID, with the "
        r"permissions `(?P<mode>\d+)`$"
    )
)
def _then_holds_new_all(calendar: Calendar, mode: str) -> None:
    assert calendar.stored() == Credentials(NEW_CLIENT, NEW_REFRESH, "cal-new")
    assert stat.S_IMODE(calendar.credentials_path.stat().st_mode) == int(mode, 8)


@then(parsers.re(r"standard error is the waiting prompt followed by one line end$"))
def _then_stderr_prompt(calendar: Calendar) -> None:
    assert calendar.world.stderr == PROMPT + "\n"


@then(parsers.re(r"standard error holds the line `(?P<line>[^`]+)`$"))
def _then_stderr_holds(calendar: Calendar, line: str) -> None:
    assert line in calendar.world.stderr, calendar.world.stderr


@then(parsers.re(r"standard error holds the line `(?P<line>[^`]+)` once$"))
def _then_stderr_holds_once(calendar: Calendar, line: str) -> None:
    assert calendar.world.stderr.count(line) == 1, calendar.world.stderr


@then(
    parsers.re(
        r"the first three lines of standard output are the sentence `(?P<sentence>[^`]+)`, "
        r"`(?P<open>[^`]+)` and a link that starts with `(?P<start>[^`]+)`$"
    )
)
def _then_first_three_lines(calendar: Calendar, sentence: str, open: str, start: str) -> None:
    lines = _lines(calendar.world)
    assert lines[:2] == [sentence, open], lines
    assert lines[2].startswith(start), lines


@then(
    parsers.re(
        r"the link carries the scope `(?P<scope>[^`]+)`, a `code_challenge_method` of `S256`, "
        r"and the listener's address as its `redirect_uri`$"
    )
)
def _then_link_carries(calendar: Calendar, scope: str) -> None:
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(calendar.link()).query)
    assert query["scope"] == [scope], query
    assert query["code_challenge_method"] == ["S256"], query
    assert query["redirect_uri"] == [f"http://127.0.0.1:{calendar.script.port}"], query


@then(
    parsers.re(
        r"the printed link starts with `(?P<start>[^`]+)` and its `redirect_uri` is the "
        r"listener's address$"
    )
)
def _then_link_starts(calendar: Calendar, start: str) -> None:
    link = calendar.link()
    assert link.startswith(start), link
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(link).query)
    assert query["redirect_uri"] == [f"http://127.0.0.1:{calendar.script.port}"], query


@then(parsers.re(r"the printed link carries the new client's ID$"))
def _then_link_client(calendar: Calendar) -> None:
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(calendar.link()).query)
    assert query["client_id"] == [NEW_CLIENT.client_id], query


@then(parsers.re(r"the browser's page says `(?P<text>[^`]+)`$"))
def _then_page(calendar: Calendar, text: str) -> None:
    pages = [(page.status, page.body) for page in calendar.script.pages]
    assert (200, text) in pages, pages


@then(
    parsers.re(
        r"the other request is answered with status 400 and the text `(?P<text>[^`]+)`, and the "
        r"answer does not contain its code$"
    )
)
def _then_other_answered(calendar: Calendar, text: str) -> None:
    page = calendar.script.pages[0]
    assert (page.status, page.body) == (400, text), page
    assert OTHER_CODE not in page.body


@then(
    parsers.re(
        r"the wait goes on, the right redirect then completes the sign-in, and the command "
        r"exits with status 0$"
    )
)
def _then_wait_went_on(calendar: Calendar) -> None:
    assert calendar.world.exit_code == 0, calendar.world.stderr
    assert [page.status for page in calendar.script.pages] == [400, 200], calendar.script.pages


@then(parsers.re(r"the listener's port is closed$"))
def _then_port_closed(calendar: Calendar) -> None:
    port = calendar.script.port
    assert port != 0, "the connect never opened a listener"
    with socket.socket() as probe:
        assert probe.connect_ex(("127.0.0.1", port)) != 0


@then(parsers.re(r"the client file's path appears in no output$"))
def _then_path_unseen(calendar: Calendar) -> None:
    assert calendar.client_path is not None
    for text in calendar.outputs():
        assert calendar.client_path.name not in text, text
        assert str(calendar.client_path) not in text, text


@then(parsers.re(r"the description text appears nowhere in standard output or standard error$"))
def _then_description_unseen(calendar: Calendar) -> None:
    assert calendar.world.exit_code == 1
    for text in calendar.outputs():
        assert DESCRIPTION not in text, text


@then(
    parsers.re(
        r"the fake client secret, the refresh token, the sign-in code and the verifier appear "
        r"in neither standard output nor standard error$"
    )
)
def _then_no_secret(calendar: Calendar) -> None:
    verifier = calendar.tokens()["code_verifier"][0]
    for secret in (SECRET_CLIENT.client_secret, NEW_REFRESH, BROWSER_CODE, verifier):
        assert secret, "a secret to look for is empty"
        for text in calendar.outputs():
            assert secret not in text, text


# --- Then: Google's record and the credentials file -----------------------------------


@then(parsers.re(r"the fake Google's record is empty$"))
def _then_record_empty(calendar: Calendar) -> None:
    assert calendar.google.seen == []


@then(
    parsers.re(
        r"the fake Google's record shows one calendar creation with the name `(?P<name>[^`]+)` "
        r"and the description `(?P<description>[^`]+)`$"
    )
)
def _then_creation(calendar: Calendar, name: str, description: str) -> None:
    created = calendar.google.requests_to("POST", "/calendar/v3/calendars")
    assert len(created) == 1, calendar.google.seen
    body = json.loads(created[0].body)
    assert (body["summary"], body["description"]) == (name, description)


@then(parsers.re(r"the fake Google's record shows no event written$"))
def _then_no_event(calendar: Calendar) -> None:
    written = [s for s in calendar.google.seen if s.method != "GET" and "/events" in s.path]
    assert written == []


@then(parsers.re(r"the fake Google's record shows no calendar creation and no revocation$"))
def _then_no_creation(calendar: Calendar) -> None:
    assert calendar.google.requests_to("POST", "/calendar/v3/calendars") == []
    assert calendar.google.requests_to("POST", "/revoke") == []
    assert calendar.google.requests_to("GET", "/calendar/v3/calendars/") != []  # it did check


@then(parsers.re(r"the fake Google's record shows one revocation of that refresh token$"))
def _then_revocation(calendar: Calendar) -> None:
    sent = calendar.google.requests_to("POST", "/revoke")
    assert len(sent) == 1, calendar.google.seen
    assert urllib.parse.parse_qs(sent[0].body.decode()) == {"token": [OLD_REFRESH]}


@then(
    parsers.re(
        r"the fake Google's record shows the code of the browser's redirect and not the pasted "
        r"one$"
    )
)
def _then_browser_code(calendar: Calendar) -> None:
    assert calendar.tokens()["code"] == [BROWSER_CODE]


@then(parsers.re(r"the fake Google's record shows no use of the other request's code$"))
def _then_other_code_unused(calendar: Calendar) -> None:
    assert calendar.tokens()["code"] == [BROWSER_CODE]  # one exchange, with the right code
    assert all(OTHER_CODE not in s.path + s.body.decode() for s in calendar.google.seen)


@then(parsers.re(r"nothing reaches the address named in the client file$"))
def _then_decoy_untouched(calendar: Calendar) -> None:
    assert calendar.decoy is not None
    assert calendar.world.exit_code == 0, calendar.world.stderr
    assert calendar.decoy.seen == []


@then(parsers.re(r"no credentials file exists$"))
def _then_no_credentials(calendar: Calendar) -> None:
    path = calendar.credentials_path
    assert not path.exists()
    assert not path.is_symlink()


@then(parsers.re(r"the credentials file is unchanged$"))
def _then_unchanged(calendar: Calendar) -> None:
    path = calendar.credentials_path
    if calendar.before is None:
        assert not path.exists()
    else:
        assert (path.read_bytes(), stat.S_IMODE(path.stat().st_mode)) == calendar.before


@then(parsers.re(r"the other file is unchanged$"))
def _then_other_unchanged(calendar: Calendar) -> None:
    assert calendar.other_file is not None
    assert calendar.other_file.read_bytes() == calendar.other_before


@then(parsers.re(r"the credentials file exists with the permissions `(?P<mode>\d+)`$"))
def _then_permissions(calendar: Calendar, mode: str) -> None:
    assert stat.S_IMODE(calendar.credentials_path.stat().st_mode) == int(mode, 8)


@then(
    parsers.re(
        r"the credentials file holds the client ID, the client secret, a refresh token and the "
        r"calendar ID$"
    )
)
def _then_holds_all(calendar: Calendar) -> None:
    assert calendar.stored() == Credentials(NEW_CLIENT, NEW_REFRESH, "cal-new")


@then(parsers.re(r"the credentials file holds the new refresh token and the same calendar ID$"))
def _then_holds_same_calendar(calendar: Calendar) -> None:
    assert calendar.stored() == Credentials(OLD_CLIENT, NEW_REFRESH, "cal-old")


@then(parsers.re(r"the credentials file holds the new calendar ID$"))
def _then_holds_new_calendar(calendar: Calendar) -> None:
    assert calendar.stored() == Credentials(OLD_CLIENT, NEW_REFRESH, "cal-new")


@then(parsers.re(r"the credentials file holds the new client's ID and secret$"))
def _then_holds_new_client(calendar: Calendar) -> None:
    assert calendar.stored() == Credentials(NEW_CLIENT, NEW_REFRESH, "cal-old")


@then(parsers.re(r"the credentials file holds the client and no refresh token and no calendar ID$"))
@then(parsers.re(r"the credentials file still holds the client$"))
def _then_holds_client_only(calendar: Calendar) -> None:
    assert calendar.stored() == Credentials(OLD_CLIENT, None, None)


@then(parsers.re(r"the credentials file holds the same client and a new refresh token$"))
def _then_holds_same_client(calendar: Calendar) -> None:
    stored = calendar.stored()
    assert stored is not None
    assert (stored.client, stored.refresh_token) == (OLD_CLIENT, NEW_REFRESH)
