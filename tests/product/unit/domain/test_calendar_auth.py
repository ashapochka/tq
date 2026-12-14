"""Tests of ``calendar_auth``: the PKCE challenge, the sign-in link and the redirect reader."""

from urllib.parse import parse_qs, urlsplit

import pytest

from tq.domain.calendar_auth import (
    CALENDAR_SCOPE,
    SignInResult,
    authorization_url,
    pkce_challenge,
    read_redirect_target,
)

ENDPOINT = "https://accounts.example.test/o/oauth2/v2/auth"
REDIRECT = "http://127.0.0.1:40123/"
STATE = "state-of-this-sign-in"
OTHER_STATE = "state-of-another-sign-in"


def test_the_pkce_challenge_is_the_s256_answer_of_rfc_7636_appendix_b() -> None:
    verifier = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"
    assert pkce_challenge(verifier) == "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM"


def test_the_pkce_challenge_has_no_padding_and_only_url_safe_characters() -> None:
    challenge = pkce_challenge("a" * 64)
    assert len(challenge) == 43
    assert set(challenge) <= set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_")


def test_the_calendar_scope_is_the_app_created_one() -> None:
    assert CALENDAR_SCOPE == "https://www.googleapis.com/auth/calendar.app.created"


def test_the_authorization_url_carries_every_parameter_of_the_sign_in() -> None:
    link = authorization_url(ENDPOINT, "the-client-id", REDIRECT, STATE, "the-challenge")
    parts = urlsplit(link)
    assert f"{parts.scheme}://{parts.netloc}{parts.path}" == ENDPOINT
    query = parse_qs(parts.query, strict_parsing=True)
    assert query["client_id"] == ["the-client-id"]
    assert query["redirect_uri"] == [REDIRECT]
    assert query["response_type"] == ["code"]
    assert query["scope"] == [CALENDAR_SCOPE]
    assert query["state"] == [STATE]
    assert query["code_challenge"] == ["the-challenge"]
    assert query["code_challenge_method"] == ["S256"]


def test_the_authorization_url_encodes_a_value_with_reserved_characters() -> None:
    link = authorization_url(ENDPOINT, "id&x=1", REDIRECT, "a b", "c")
    query = parse_qs(urlsplit(link).query)
    assert query["client_id"] == ["id&x=1"]
    assert query["state"] == ["a b"]
    assert "x" not in query


def test_the_authorization_url_is_one_line_without_spaces() -> None:
    link = authorization_url(ENDPOINT, "id", REDIRECT, "a b", "c")
    assert " " not in link
    assert "\n" not in link


def test_the_sign_in_result_defaults_to_no_code_and_no_error() -> None:
    result = SignInResult(kind="time_up")
    assert (result.kind, result.code, result.error) == ("time_up", "", "")


def test_a_request_target_with_the_right_state_and_a_code_gives_the_code() -> None:
    result = read_redirect_target(f"/?state={STATE}&code=the-code", STATE)
    assert result == SignInResult(kind="code", code="the-code")


def test_the_code_is_decoded_from_its_percent_form() -> None:
    result = read_redirect_target(f"/?state={STATE}&code=4%2F0Abc-d_e", STATE)
    assert result == SignInResult(kind="code", code="4/0Abc-d_e")


def test_the_parameters_may_come_in_either_order() -> None:
    result = read_redirect_target(f"/?code=the-code&scope=x&state={STATE}", STATE)
    assert result == SignInResult(kind="code", code="the-code")


def test_a_pasted_whole_address_is_read_like_a_request_target() -> None:
    address = f"http://127.0.0.1:40123/?state={STATE}&code=the-code&scope=s"
    assert read_redirect_target(address, STATE) == SignInResult(kind="code", code="the-code")


def test_a_pasted_address_with_spaces_and_a_line_end_around_it_is_read() -> None:
    address = f"  http://localhost:1/?state={STATE}&code=the-code \r\n"
    assert read_redirect_target(address, STATE) == SignInResult(kind="code", code="the-code")


def test_googles_error_gives_a_refused_result_with_the_error() -> None:
    result = read_redirect_target(f"/?state={STATE}&error=access_denied", STATE)
    assert result == SignInResult(kind="refused", error="access_denied")


def test_a_pasted_address_with_googles_error_gives_a_refused_result() -> None:
    address = f"http://127.0.0.1:9/?error=access_denied&state={STATE}"
    assert read_redirect_target(address, STATE) == SignInResult(
        kind="refused", error="access_denied"
    )


def test_another_error_value_is_handed_on_as_it_came() -> None:
    result = read_redirect_target(f"/?state={STATE}&error=server_error", STATE)
    assert result == SignInResult(kind="refused", error="server_error")


def test_a_state_that_differs_is_reported_as_another_sign_in() -> None:
    result = read_redirect_target(f"/?state={OTHER_STATE}&code=the-code", STATE)
    assert result.kind == "wrong_state"
    assert result.code == ""


def test_a_wrong_state_never_hands_on_its_code() -> None:
    result = read_redirect_target(f"/?state={OTHER_STATE}&code=secret-code-1", STATE)
    assert "secret-code-1" not in repr(result)


@pytest.mark.parametrize(
    "target",
    [
        pytest.param("", id="empty"),
        pytest.param("   ", id="blank"),
        pytest.param("hello there", id="words"),
        pytest.param("/", id="no query"),
        pytest.param("/favicon.ico", id="another path"),
        pytest.param(f"/?state={STATE}", id="state only"),
        pytest.param("/?code=the-code", id="code without state"),
        pytest.param("http://127.0.0.1:1/?x=1", id="address without the parameters"),
    ],
)
def test_a_target_without_a_state_and_a_code_or_error_is_unusable(target: str) -> None:
    assert read_redirect_target(target, STATE) == SignInResult(kind="unusable")
