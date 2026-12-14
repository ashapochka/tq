"""Service layer: connecting tq to Google Calendar (sign in, keep or create the calendar)."""

import time
from collections.abc import Callable

from tq.domain.calendar_auth import SignInResult, authorization_url, pkce_challenge
from tq.domain.calendar_client import (
    ConnectOutcome,
    OAuthClient,
    calendar_description,
    sign_in_minutes,
)
from tq.domain.calendar_errors import (
    SHORT_CODE,
    NoClientError,
    SignInRefusedError,
    SignInTimeoutError,
)
from tq.domain.settings import Settings
from tq.service.calendar_sign_in import SignInWait
from tq.storage.calendar_client_file import read_client_file
from tq.storage.calendar_credentials import (
    Credentials,
    CredentialsDamagedError,
    CredentialsStore,
    credentials_store,
)
from tq.storage.calendar_random import random_text
from tq.storage.calendar_redirect import RedirectListener
from tq.storage.google_calendar import GoogleCalendar
from tq.storage.google_http import GoogleHttp
from tq.storage.google_oauth import AUTHORIZATION_ENDPOINT, GoogleSignIn


class CalendarConnection:
    """The connect action, with its Google calls and its random source passed in."""

    def __init__(
        self,
        settings: Settings,
        store: CredentialsStore,
        sign_in: GoogleSignIn,
        calendar: GoogleCalendar,
        open_listener: Callable[[], RedirectListener],
        random_text: Callable[[], str],
        clock: Callable[[], float],
    ) -> None:
        """Keep the parts of the connect.

        Args:
            settings: The program's name and the limits.
            store: The credentials file.
            sign_in: The token calls.
            calendar: The calendar calls.
            open_listener: Opens the listener of the browser's redirect.
            random_text: Gives the random text for a verifier or a state.
            clock: A monotonic clock, in seconds.
        """
        self._settings = settings
        self._store = store
        self._sign_in = sign_in
        self._calendar = calendar
        self._open_listener = open_listener
        self._random_text = random_text
        self._clock = clock

    def connect(
        self,
        client_file: str | None,
        show_link: Callable[[str], None],
        terminal_fd: int | None,
        read_pasted_line: Callable[[], str | None],
        ask_again: Callable[[], None],
    ) -> ConnectOutcome:
        """Sign in, keep or create the calendar and write the credentials file last.

        Args:
            client_file: The typed path of the client file, or ``None`` to use the stored client.
            show_link: Shows the sign-in link to the user.
            terminal_fd: The terminal to watch for a pasted address, or ``None``.
            read_pasted_line: Reads one pasted line; ``None`` at the end of the input.
            ask_again: Asks again after a line that is not the address.

        Returns:
            What happened to the calendar.

        Raises:
            CalendarError: Any refusal; the credentials file is then as it was.
        """
        program = self._settings.command
        stored = self._read_stored(client_file is not None)
        client = self._client(client_file, stored)
        verifier, state = self._random_text(), self._random_text()
        with self._open_listener() as listener:
            redirect_uri = f"http://127.0.0.1:{listener.port}"
            show_link(
                authorization_url(
                    AUTHORIZATION_ENDPOINT,
                    client.client_id,
                    redirect_uri,
                    state,
                    pkce_challenge(verifier),
                )
            )
            wait = SignInWait(listener, self._clock, self._settings.calendar_sign_in_seconds)
            result = wait.wait(state, terminal_fd, read_pasted_line, ask_again)
        # the listener is closed before tq talks to Google (ADR-49 rule 2)
        if result.kind != "code":
            raise self._refusal(result, program)
        grant = self._sign_in.exchange_code(client, result.code, verifier, redirect_uri)
        known_id = None if stored is None else stored.calendar_id
        if known_id is not None and self._calendar.reachable(grant.access_token, known_id):
            calendar_id, created = known_id, False
        else:
            calendar_id = self._calendar.create(
                grant.access_token, program, calendar_description(program)
            )
            created = True
        self._store.write(Credentials(client, grant.refresh_token, calendar_id))
        return ConnectOutcome(reconnected=known_id is not None, calendar_created=created)

    def _read_stored(self, client_file_given: bool) -> Credentials | None:
        """Read the stored credentials; a damaged file counts as none when a new client came."""
        try:
            return self._store.read()
        except CredentialsDamagedError:
            if client_file_given:
                return None
            raise

    def _client(self, client_file: str | None, stored: Credentials | None) -> OAuthClient:
        if client_file is not None:
            return read_client_file(client_file, self._settings.calendar_max_read_bytes)
        if stored is None:
            raise NoClientError(
                f"{self._settings.command} has no Google client yet.", "give_client_file"
            )
        return stored.client

    def _refusal(
        self, result: SignInResult, program: str
    ) -> SignInRefusedError | SignInTimeoutError:
        if result.kind == "time_up":
            limit = sign_in_minutes(self._settings.calendar_sign_in_seconds)
            return SignInTimeoutError(
                f"No sign-in arrived within {limit}, so {program} is not connected.", "again"
            )
        if result.kind == "refused":
            if result.error == "access_denied":
                return SignInRefusedError(
                    f"The sign-in was declined, so {program} is not connected.", "again_allow"
                )
            detail = f" ({result.error})" if SHORT_CODE.fullmatch(result.error) else ""
            return SignInRefusedError(
                f"The sign-in failed{detail}, so {program} is not connected.", "again"
            )
        return SignInRefusedError(
            f"That address comes from another sign-in, so {program} is not connected.",
            "again_paste",
        )


def calendar_connection(settings: Settings) -> CalendarConnection:
    """Build the connect action with the real storage objects.

    Args:
        settings: The configured names, limits and program name.

    Returns:
        The connect action.

    Raises:
        TqError: If the data folder cannot be used.
    """
    http = GoogleHttp(
        settings.calendar_timeout_seconds, settings.calendar_max_read_bytes, settings.command
    )

    def open_listener() -> RedirectListener:
        return RedirectListener(
            settings.calendar_max_read_bytes, settings.calendar_timeout_seconds, settings.command
        )

    return CalendarConnection(
        settings,
        credentials_store(settings),
        GoogleSignIn(http),
        GoogleCalendar(http),
        open_listener,
        random_text,
        time.monotonic,
    )
