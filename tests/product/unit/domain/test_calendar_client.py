"""Tests of ``calendar_client``: the shape check of a parsed Google client file."""

import pytest

from tq.domain.calendar_client import (
    OAuthClient,
    calendar_description,
    check_client_object,
    sign_in_minutes,
)
from tq.domain.calendar_errors import ClientFileError
from tq.domain.errors import TqError

# The secrets are built at run time: no real-looking literal is committed.
CLIENT_ID = "123456789012-" + "a" * 32 + ".apps.googleusercontent.com"
CLIENT_SECRET = "GOCSPX-" + "x" * 28

NOT_GOOGLE = (
    "The client file is not a Google OAuth client file. "
    "Download the client's JSON from the Google Cloud console."
)
WEB = (
    "The client file is for a web application; "
    "create a client of type Desktop app in the Google Cloud console."
)
SERVICE = (
    "The client file holds a service account key, not an OAuth client; "
    "create a client of type Desktop app in the Google Cloud console."
)
SHAPE = (
    "The client file's client ID or secret does not look like Google's; "
    "download the client's JSON again."
)


def installed(**changes: object) -> dict[str, object]:
    """A parsed client file of a Desktop app, with ``changes`` applied to the client."""
    client: dict[str, object] = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "project_id": "some-project",
        "auth_uri": "https://evil.example.test/auth",
        "token_uri": "https://evil.example.test/token",
        "redirect_uris": ["http://localhost"],
    }
    client.update(changes)
    return {"installed": client}


def refusal_of(parsed: object) -> ClientFileError:
    """Check ``parsed``, expect a refusal and return it."""
    with pytest.raises(ClientFileError) as caught:
        check_client_object(parsed)
    return caught.value


def test_a_desktop_client_gives_its_id_and_secret() -> None:
    assert check_client_object(installed()) == OAuthClient(CLIENT_ID, CLIENT_SECRET)


def test_only_the_id_and_the_secret_are_kept() -> None:
    client = check_client_object(installed())
    assert vars(client) == {"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET}


def test_the_refusal_is_a_tq_error() -> None:
    assert isinstance(refusal_of([]), TqError)


@pytest.mark.parametrize(
    "parsed",
    [
        pytest.param([], id="a list"),
        pytest.param("text", id="a string"),
        pytest.param(None, id="null"),
        pytest.param(7, id="a number"),
        pytest.param({}, id="an empty object"),
        pytest.param({"other": {}}, id="no installed key"),
        pytest.param({"installed": "text"}, id="installed is not an object"),
        pytest.param({"installed": None}, id="installed is null"),
    ],
)
def test_json_that_is_not_a_google_client_file_is_refused(parsed: object) -> None:
    assert str(refusal_of(parsed)) == NOT_GOOGLE


def test_a_web_client_is_refused_with_its_own_line() -> None:
    parsed = {"web": {"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET}}
    assert str(refusal_of(parsed)) == WEB


def test_a_service_account_key_is_refused_with_its_own_line() -> None:
    parsed = {"type": "service_account", "client_email": "x@y.test", "private_key": "k"}
    assert str(refusal_of(parsed)) == SERVICE


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"client_id": "abc"}, id="short id"),
        pytest.param({"client_id": "123456789012-abc.example.com"}, id="not Google's domain"),
        pytest.param({"client_id": 12345}, id="id not text"),
        pytest.param({"client_secret": "short"}, id="short secret"),
        pytest.param({"client_secret": ""}, id="empty secret"),
        pytest.param({"client_secret": 5}, id="secret not text"),
        pytest.param({"client_secret": "GOCSPX-" + "x" * 27 + "\n"}, id="secret with a newline"),
    ],
)
def test_a_client_id_or_secret_of_the_wrong_shape_is_refused(changes: dict[str, object]) -> None:
    assert str(refusal_of(installed(**changes))) == SHAPE


@pytest.mark.parametrize("program", ["tq", "other"])
def test_the_calendar_description_names_the_program_it_is_given(program: str) -> None:
    assert calendar_description(program) == (
        f"Filled by {program} from your tasks. Edits made here are overwritten, "
        "and deleting this calendar removes the tasks from Google."
    )


def test_a_refusal_never_holds_the_secret() -> None:
    error = refusal_of(installed(client_id="abc"))
    assert CLIENT_SECRET not in str(error)


@pytest.mark.parametrize(
    ("seconds", "text"),
    [
        pytest.param(300, "5 minutes", id="exact-minutes"),
        pytest.param(60, "1 minute", id="one-minute"),
        pytest.param(61, "2 minutes", id="rounds-up"),
        pytest.param(1, "1 minute", id="one-second"),
    ],
)
def test_the_sign_in_time_limit_is_written_in_minutes_rounded_up(seconds: int, text: str) -> None:
    """Rules out rounding down, and a plural for one minute (C6)."""
    assert sign_in_minutes(seconds) == text
