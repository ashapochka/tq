"""Creating the calendar and checking it is still there, against a fake Google on loopback."""

import json
from collections.abc import Iterator

import pytest

from support.fake_google import FakeGoogle
from tq.storage.calendar_failures import (
    CalendarApiDisabledError,
    CalendarIdMissingError,
    GoogleAnswerError,
)
from tq.storage.google_calendar import CALENDAR_API, GoogleCalendar
from tq.storage.google_http import GoogleHttp

DISABLED = {"error": {"code": 403, "errors": [{"reason": "accessNotConfigured"}]}}


@pytest.fixture
def google() -> Iterator[FakeGoogle]:
    with FakeGoogle() as fake:
        yield fake


@pytest.fixture
def calendar(google: FakeGoogle) -> GoogleCalendar:
    return GoogleCalendar(GoogleHttp(2, 4096, "tq"), api=google.url + "/v3")


def test_a_failed_check_names_the_program_of_the_client(google: FakeGoogle) -> None:
    """Rules out a hard-coded program name in an answer error built by the calendar."""
    other = GoogleCalendar(GoogleHttp(2, 4096, "other"), api=google.url + "/v3")
    google.queue(500, "{}")
    with pytest.raises(GoogleAnswerError) as caught:
        other.reachable("acc", "cal")
    assert (
        str(caught.value) == "Google answered with an error (HTTP 500), so other is not connected."
    )


def test_the_api_address_is_google_calendar_v3_over_https() -> None:
    """Guards the constant (ADR-47 rule 8) against a typo or a plain http address."""
    assert CALENDAR_API == "https://www.googleapis.com/calendar/v3"


def test_a_calendar_is_created_with_its_name_and_description(
    google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out a missing name or description, a missing token, or a wrong id returned."""
    google.queue(200, '{"id": "cal-id@group", "summary": "tq"}')
    assert calendar.create("acc-1", "tq", "Filled by tq") == "cal-id@group"
    sent = google.seen[0]
    assert (sent.method, sent.path) == ("POST", "/v3/calendars")
    assert sent.headers["authorization"] == "Bearer acc-1"
    body = json.loads(sent.body)
    assert (body["summary"], body["description"]) == ("tq", "Filled by tq")


@pytest.mark.parametrize(
    "body", ["{}", '{"id": ""}', '{"id": 7}'], ids=["empty", "blank", "number"]
)
def test_a_creation_answer_without_an_id_is_refused(
    body: str, google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out an empty or missing calendar id stored as a connection (C4)."""
    google.queue(200, body)
    with pytest.raises(CalendarIdMissingError) as caught:
        calendar.create("acc", "tq", "d")
    assert str(caught.value) == "Google's answer held no calendar ID, so tq is not connected."
    assert caught.value.hint == "again_later"


def test_creating_with_the_api_off_names_the_disabled_api(
    google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out the generic answer line for a project without the Calendar API."""
    google.queue(403, json.dumps(DISABLED))
    with pytest.raises(CalendarApiDisabledError):
        calendar.create("acc", "tq", "d")


def test_creating_refused_by_another_answer_is_a_google_answer(
    google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out an id read out of an error body."""
    google.queue(500, "{}")
    with pytest.raises(GoogleAnswerError):
        calendar.create("acc", "tq", "d")


def test_a_reachable_calendar_lists_one_event_with_the_token(
    google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out a listing without ``maxResults=1`` or without the Bearer token."""
    google.queue(200, '{"items": []}')
    assert calendar.reachable("acc-2", "cal-id") is True
    sent = google.seen[0]
    assert (sent.method, sent.path) == ("GET", "/v3/calendars/cal-id/events?maxResults=1")
    assert sent.headers["authorization"] == "Bearer acc-2"


def test_the_calendar_id_is_quoted_in_the_path(
    google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out an id from a file reaching the path raw (``/`` or a space would change it)."""
    calendar.reachable("acc", "a b/c")
    assert google.seen[0].path == "/v3/calendars/a%20b%2Fc/events?maxResults=1"


def test_a_404_means_the_calendar_cannot_be_reached(
    google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out an error for a deleted calendar (tq then creates a new one)."""
    google.queue(404, '{"error": {"code": 404}}')
    assert calendar.reachable("acc", "gone") is False


@pytest.mark.parametrize(
    "status", [pytest.param(401, id="unauthorized"), pytest.param(500, id="server-error")]
)
def test_any_other_failure_of_the_check_refuses(
    status: int, google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out ``False`` for a failure that is not a 404 (tq would create a second calendar)."""
    google.queue(status, "{}")
    with pytest.raises(GoogleAnswerError):
        calendar.reachable("acc", "cal")


def test_the_check_with_the_api_off_names_the_disabled_api(
    google: FakeGoogle, calendar: GoogleCalendar
) -> None:
    """Rules out the generic line for a 403 ``accessNotConfigured`` on the check."""
    google.queue(403, json.dumps(DISABLED))
    with pytest.raises(CalendarApiDisabledError):
        calendar.reachable("acc", "cal")
