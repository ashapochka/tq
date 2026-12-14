"""Service layer: ending the Google sign-in and clearing the token and the calendar."""

from tq.domain.calendar_client import DisconnectOutcome
from tq.domain.settings import Settings
from tq.storage.calendar_credentials import Credentials, CredentialsStore, credentials_store
from tq.storage.google_http import GoogleHttp
from tq.storage.google_oauth import GoogleSignIn


def disconnect_calendar(store: CredentialsStore, sign_in: GoogleSignIn) -> DisconnectOutcome:
    """Revoke the refresh token and keep only the client in the credentials file.

    Args:
        store: The credentials file.
        sign_in: The calls to Google's revoke endpoint.

    Returns:
        ``not_connected`` when there was no token (nothing is sent), ``revoked``, or
        ``already_ended`` when Google said the sign-in had ended already.

    Raises:
        CalendarError: Google did not end the sign-in; the file is left as it was.
    """
    credentials = store.read()
    if credentials is None or credentials.refresh_token is None:
        return "not_connected"
    revoked = sign_in.revoke(credentials.refresh_token)
    store.write(Credentials(credentials.client, None, None))
    return "revoked" if revoked else "already_ended"


def calendar_disconnection(settings: Settings) -> tuple[CredentialsStore, GoogleSignIn]:
    """Build the real credentials store and sign-in calls.

    Args:
        settings: The configured file name and limits.

    Returns:
        The store and the sign-in object for ``disconnect_calendar``.

    Raises:
        TqError: If the data folder cannot be used.
    """
    http = GoogleHttp(
        settings.calendar_timeout_seconds, settings.calendar_max_read_bytes, settings.command
    )
    return credentials_store(settings), GoogleSignIn(http)
