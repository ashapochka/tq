"""How a Google answer becomes one of tq's words (design: Texts, the connect refusals)."""

from collections.abc import Mapping

import pytest

from tq.domain.calendar_errors import CalendarError, SignInRefusedError
from tq.storage.calendar_failures import (
    CalendarApiDisabledError,
    DisconnectRefusedError,
    GoogleAnswerError,
    GoogleUnreachableError,
    InsecureUrlError,
    google_error,
)

TAIL = "so tq is not connected."
ANSWER = "Google answered with an error (HTTP {}), " + TAIL
ANSWER_WITH_REASON = "Google answered with an error (HTTP {}, {}), " + TAIL


def nested(reason: str) -> Mapping[str, object]:
    """The shape of a Google API error: ``error`` holds ``errors`` with a ``reason``."""
    return {"error": {"code": 403, "message": "long text", "errors": [{"reason": reason}]}}


def test_invalid_grant_is_a_refused_sign_in_code() -> None:
    """Rules out an ``invalid_grant`` that reads as no network or as a generic answer."""
    error = google_error(400, {"error": "invalid_grant", "error_description": "Bad"}, "tq")
    assert isinstance(error, SignInRefusedError)
    assert str(error) == "Google refused the sign-in code (invalid_grant), so tq is not connected."
    assert error.hint == "again"


def test_a_403_access_not_configured_is_the_disabled_api() -> None:
    """Rules out the generic answer line for a project without the Calendar API."""
    error = google_error(403, nested("accessNotConfigured"), "tq")
    assert isinstance(error, CalendarApiDisabledError)
    assert str(error) == "The Google Calendar API is not enabled in your Google Cloud project."
    assert error.hint == "enable_api"


def test_the_disabled_api_cause_takes_no_program() -> None:
    """Rules out a program name in a text that names none."""
    assert str(CalendarApiDisabledError()) == (
        "The Google Calendar API is not enabled in your Google Cloud project."
    )


def test_access_not_configured_on_another_status_is_a_plain_answer() -> None:
    """Rules out reading the reason without the 403 (the table row names both)."""
    error = google_error(500, nested("accessNotConfigured"), "tq")
    assert type(error) is GoogleAnswerError


def test_an_error_code_string_is_the_reason() -> None:
    """Rules out dropping the token endpoint's short ``error`` code."""
    error = google_error(400, {"error": "invalid_request"}, "tq")
    assert type(error) is GoogleAnswerError
    assert str(error) == ANSWER_WITH_REASON.format(400, "invalid_request")
    assert error.hint == "again_later"


def test_a_nested_reason_is_the_reason() -> None:
    """Rules out dropping the ``reason`` of an API error."""
    error = google_error(403, nested("rateLimitExceeded"), "tq")
    assert str(error) == ANSWER_WITH_REASON.format(403, "rateLimitExceeded")


def test_no_body_gives_the_status_alone() -> None:
    """Rules out a ``None`` or an empty reason written into the line."""
    assert str(google_error(502, {}, "tq")) == ANSWER.format(502)


def test_the_answer_names_the_program_it_is_given() -> None:
    """Rules out a hard-coded program name."""
    error = google_error(502, {}, "other")
    assert str(error) == "Google answered with an error (HTTP 502), so other is not connected."


@pytest.mark.parametrize(
    "reason",
    [
        pytest.param("has space", id="space"),
        pytest.param("with-dash", id="dash"),
        pytest.param("digits9", id="digit"),
        pytest.param("a" * 41, id="one-too-long"),
        pytest.param("", id="empty"),
        pytest.param("Quota exceeded for project 123", id="a-message"),
    ],
)
def test_a_reason_that_is_not_a_short_code_is_left_out(reason: str) -> None:
    """Rules out Google's free text (or a forged body) reaching the user's terminal."""
    assert str(google_error(400, {"error": reason}, "tq")) == ANSWER.format(400)


@pytest.mark.parametrize(
    "reason", [pytest.param("a", id="one-letter"), pytest.param("a" * 40, id="forty-letters")]
)
def test_a_reason_of_one_to_forty_letters_is_kept(reason: str) -> None:
    """Passes (boundary guard): the ends of ``[A-Za-z_]{1,40}`` are accepted."""
    error = google_error(400, {"error": reason}, "tq")
    assert str(error) == ANSWER_WITH_REASON.format(400, reason)


def test_a_description_is_never_written() -> None:
    """Rules out ``error_description`` or ``message`` text in the line."""
    body = {"error": "bad_thing", "error_description": "SECRETWORDS", "message": "SECRETWORDS"}
    assert "SECRETWORDS" not in str(google_error(400, body, "tq"))


def test_the_unreachable_cause_and_hint() -> None:
    """Rules out a missing timeout, a missing program, or a hint inside the cause."""
    error = GoogleUnreachableError(10, "tq")
    assert str(error) == (
        "Google could not be reached (no network, or no answer within 10 seconds), "
        "so tq is not connected."
    )
    assert error.hint == "check_connection"


def test_the_unreachable_cause_names_the_timeout_and_program_it_is_given() -> None:
    """Rules out a hard-coded timeout or program name."""
    assert str(GoogleUnreachableError(7, "other")) == (
        "Google could not be reached (no network, or no answer within 7 seconds), "
        "so other is not connected."
    )


def test_a_disconnect_that_could_not_reach_google() -> None:
    """Rules out a status or a reason in the unreachable disconnect line."""
    error = DisconnectRefusedError(None, None, "tq")
    assert str(error) == "Google could not be reached, so tq is still connected."
    assert error.hint == "try_later"


def test_a_disconnect_refused_by_a_400_with_a_reason() -> None:
    """Rules out dropping the status or the reason."""
    error = DisconnectRefusedError(400, "invalid_request", "tq")
    assert str(error) == (
        "Google refused to end the sign-in (HTTP 400, invalid_request), so tq is still connected."
    )
    assert error.hint == "try_later"


def test_a_disconnect_refused_by_a_400_without_a_reason() -> None:
    """Rules out a dangling comma when no reason is known."""
    error = DisconnectRefusedError(400, None, "tq")
    assert str(error) == "Google refused to end the sign-in (HTTP 400), so tq is still connected."


def test_a_disconnect_refusal_names_the_program_it_is_given() -> None:
    """Rules out a hard-coded program name in either disconnect line."""
    assert str(DisconnectRefusedError(None, None, "other")) == (
        "Google could not be reached, so other is still connected."
    )
    assert str(DisconnectRefusedError(400, None, "other")) == (
        "Google refused to end the sign-in (HTTP 400), so other is still connected."
    )


def test_the_insecure_url_cause_has_no_hint() -> None:
    """Rules out a hint on a refusal only a bug can give."""
    error = InsecureUrlError("other")
    assert str(error) == "other refused to send a request to Google without encryption."
    assert error.hint is None


@pytest.mark.parametrize(
    "error",
    [
        pytest.param(GoogleUnreachableError(1, "tq"), id="unreachable"),
        pytest.param(GoogleAnswerError(500, None, "tq"), id="answer"),
        pytest.param(CalendarApiDisabledError(), id="disabled"),
        pytest.param(DisconnectRefusedError(None, None, "tq"), id="disconnect"),
        pytest.param(InsecureUrlError("tq"), id="insecure"),
    ],
)
def test_the_error_kinds_are_calendar_errors(error: CalendarError) -> None:
    """Rules out an error class the cli would not catch with the others."""
    assert isinstance(error, CalendarError)
