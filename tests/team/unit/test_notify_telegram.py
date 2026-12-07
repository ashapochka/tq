"""Telegram's notice text and its send (D2), against a fake local server."""

import html
import json
import socket
from collections.abc import Iterator
from pathlib import Path

import pytest

from notify_lib.settings import NotifierError, Settings, load_settings
from notify_lib.telegram import MAX_LENGTH, notice_text, send_message
from team_support.fake_http import FakeServer, fake_server
from team_support.notifier_files import fake_token, write_config

OK = json.dumps({"ok": True}).encode()


def refusal(code: int, description: str, **parameters: int) -> bytes:
    body = {"ok": False, "error_code": code, "description": description}
    if parameters:
        return json.dumps({**body, "parameters": parameters}).encode()
    return json.dumps(body).encode()


@pytest.fixture
def server() -> Iterator[FakeServer]:
    with fake_server() as fake:
        yield fake


def settings_for(tmp_path: Path, api: str, extra_top: str = "") -> Settings:
    return load_settings(write_config(tmp_path, telegram_api=api, extra_top=extra_top))


def failure(settings: Settings, slept: list[float] | None = None) -> NotifierError:
    record: list[float] = [] if slept is None else slept
    with pytest.raises(NotifierError) as error:
        send_message(settings, "text", sleep=record.append)
    leaked_in = [str(error.value), repr(error.value)]
    assert all(fake_token() not in text for text in leaked_in)
    assert error.value.__cause__ is None
    assert error.value.__context__ is None or error.value.__suppress_context__
    return error.value


def test_notice_text_is_a_bold_title_a_blank_line_and_the_body() -> None:
    assert notice_text("Title", "Body") == "<b>Title</b>\n\nBody"


def test_notice_text_escapes_markup_and_quotes() -> None:
    text = notice_text('a<id>&"', "<i>x</i> & 'y'")
    assert text == "<b>a&lt;id&gt;&amp;&quot;</b>\n\n&lt;i&gt;x&lt;/i&gt; &amp; &#x27;y&#x27;"


def test_notice_text_with_an_empty_body_is_the_title_alone() -> None:
    assert notice_text("Title", "") == "<b>Title</b>"


def test_notice_text_cuts_a_long_body_with_a_marker() -> None:
    text = notice_text("T", "x" * 5000)
    assert MAX_LENGTH == 4096
    assert len(text) == MAX_LENGTH
    assert text.startswith("<b>T</b>\n\nxxx")
    assert text.endswith("x\n[cut]")


def test_notice_text_does_not_split_an_entity_when_it_cuts() -> None:
    text = notice_text("T", "&" * 5000)
    assert len(text) == MAX_LENGTH
    assert text.endswith("&amp;\n[cut]")
    kept = text[len("<b>T</b>\n\n") : -len("\n[cut]")]
    assert html.unescape(kept) == "&" * len(html.unescape(kept))
    assert kept == "&amp;" * (len(kept) // 5)


def test_notice_text_of_exactly_the_limit_is_not_cut() -> None:
    body = "x" * (MAX_LENGTH - len("<b>T</b>\n\n"))
    text = notice_text("T", body)
    assert len(text) == MAX_LENGTH
    assert "[cut]" not in text


def test_send_message_posts_the_json_request(server: FakeServer, tmp_path: Path) -> None:
    server.queue(200, OK)
    send_message(settings_for(tmp_path, server.url), "<b>hi</b>")
    (request,) = server.requests
    assert request.method == "POST"
    assert request.path == f"/bot{fake_token()}/sendMessage"
    assert request.headers["content-type"] == "application/json"
    assert json.loads(request.body) == {
        "chat_id": "42",
        "text": "<b>hi</b>",
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }


def test_send_message_reports_an_ok_false_answer(server: FakeServer, tmp_path: Path) -> None:
    server.queue(400, refusal(400, "Bad Request: chat not found"))
    error = failure(settings_for(tmp_path, server.url))
    assert str(error) == "Telegram answered 400: Bad Request: chat not found"


def test_send_message_reports_a_non_json_http_error(server: FakeServer, tmp_path: Path) -> None:
    server.queue(502, b"<html>bad gateway</html>")
    error = failure(settings_for(tmp_path, server.url))
    assert str(error) == "Telegram answered HTTP 502"


def test_send_message_times_out_on_a_server_that_never_answers(
    server: FakeServer, tmp_path: Path
) -> None:
    server.never_answer()
    error = failure(settings_for(tmp_path, server.url, extra_top="timeout_seconds = 0.3"))
    assert str(error) == "Telegram did not answer within 0.3 seconds"


def test_send_message_reports_no_connection(tmp_path: Path) -> None:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    error = failure(settings_for(tmp_path, f"http://127.0.0.1:{port}"))
    assert str(error).startswith("Telegram could not be reached: ")


def test_send_message_reports_a_malformed_api_base(tmp_path: Path) -> None:
    error = failure(settings_for(tmp_path, "not a url"))
    assert str(error) == "Telegram could not be reached: the address is malformed"


def test_send_message_reports_a_non_numeric_port_as_a_malformed_address(tmp_path: Path) -> None:
    error = failure(settings_for(tmp_path, "http://127.0.0.1:abc"))
    assert str(error) == "Telegram could not be reached: the address is malformed"


def test_notice_text_cuts_a_long_title_before_escaping_it() -> None:
    text = notice_text("&" * 300, "")
    assert text == f"<b>{'&amp;' * 256}</b>"
    assert len(text) <= MAX_LENGTH


def test_notice_text_with_a_long_title_and_body_stays_within_the_limit() -> None:
    text = notice_text("&" * 300, "<" * 5000)
    assert len(text) <= MAX_LENGTH
    assert text.startswith(f"<b>{'&amp;' * 256}</b>\n\n&lt;")
    assert text.endswith("&lt;\n[cut]")


def test_a_429_is_retried_once_after_its_retry_after(server: FakeServer, tmp_path: Path) -> None:
    server.queue(429, refusal(429, "Too Many Requests", retry_after=3))
    server.queue(200, OK)
    slept: list[float] = []
    send_message(settings_for(tmp_path, server.url), "t", sleep=slept.append)
    assert slept == [3]
    assert len(server.requests) == 2


@pytest.mark.parametrize(("given", "waited"), [(100, 30), (30, 30)])
def test_the_retry_wait_is_capped_at_30(
    server: FakeServer, tmp_path: Path, given: int, waited: int
) -> None:
    server.queue(429, refusal(429, "Too Many Requests", retry_after=given))
    server.queue(200, OK)
    slept: list[float] = []
    send_message(settings_for(tmp_path, server.url), "t", sleep=slept.append)
    assert slept == [waited]


def test_the_retry_wait_is_one_second_without_retry_after(
    server: FakeServer, tmp_path: Path
) -> None:
    server.queue(429, refusal(429, "Too Many Requests"))
    server.queue(200, OK)
    slept: list[float] = []
    send_message(settings_for(tmp_path, server.url), "t", sleep=slept.append)
    assert slept == [1]


def test_a_second_429_is_reported(server: FakeServer, tmp_path: Path) -> None:
    server.queue(429, refusal(429, "Too Many Requests", retry_after=1))
    server.queue(429, refusal(429, "Too Many Requests", retry_after=1))
    slept: list[float] = []
    error = failure(settings_for(tmp_path, server.url), slept)
    assert str(error) == "Telegram answered 429: Too Many Requests"
    assert slept == [1]
    assert len(server.requests) == 2
