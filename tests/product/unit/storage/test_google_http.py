"""The one module that talks to Google over HTTP (ADR-47 rule 8, ADR-49): what it sends, what it
refuses and how it turns every failure into tq's own error."""

import json
import socket
import threading
from collections.abc import Iterator
from contextlib import contextmanager

import pytest

from support.fake_google import FakeGoogle
from tq.storage.calendar_failures import GoogleUnreachableError, InsecureUrlError
from tq.storage.google_http import GoogleHttp, HttpReply

MAX_BYTES = 4096


@pytest.fixture
def google() -> Iterator[FakeGoogle]:
    with FakeGoogle() as fake:
        yield fake


@pytest.fixture
def http() -> GoogleHttp:
    return GoogleHttp(timeout_seconds=2, max_bytes=MAX_BYTES, program="tq")


@contextmanager
def raw_server(answer: bytes | None) -> Iterator[str]:
    """A loopback server that sends ``answer`` as is to one client, or nothing when ``None``
    (it then holds the connection open until the test ends)."""
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    done = threading.Event()
    held: list[socket.socket] = []

    def serve() -> None:
        try:
            conn, _ = listener.accept()
        except OSError:
            return
        held.append(conn)
        conn.recv(65536)
        if answer is not None:
            conn.sendall(answer)
            conn.close()
        else:
            done.wait(10)

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{listener.getsockname()[1]}/x"
    finally:
        done.set()
        for conn in held:
            conn.close()
        listener.close()
        thread.join()


# --- what is sent -----------------------------------------------------------------------


def test_post_form_sends_the_fields_form_encoded(google: FakeGoogle, http: GoogleHttp) -> None:
    """Rules out a JSON body or an unencoded value in a form post."""
    google.queue(200, '{"ok": true}')
    reply = http.post_form(google.url + "/token", {"code": "a b&c", "grant_type": "x"})
    sent = google.seen[0]
    assert (sent.method, sent.path) == ("POST", "/token")
    assert sent.headers["content-type"] == "application/x-www-form-urlencoded"
    assert sent.body == b"code=a+b%26c&grant_type=x"
    assert reply == HttpReply(200, {"ok": True})


def test_post_form_sends_no_bearer_header(google: FakeGoogle, http: GoogleHttp) -> None:
    """Rules out a token header on the token exchange."""
    http.post_form(google.url + "/token", {"a": "b"})
    assert "authorization" not in google.seen[0].headers


def test_request_json_sends_the_bearer_header_and_the_json_body(
    google: FakeGoogle, http: GoogleHttp
) -> None:
    """Rules out a missing or misspelled Authorization header and a form-encoded body."""
    google.queue(200, '{"id": "cal"}')
    reply = http.request_json("POST", google.url + "/calendars", "tok-1", {"summary": "tq"})
    sent = google.seen[0]
    assert (sent.method, sent.path) == ("POST", "/calendars")
    assert sent.headers["authorization"] == "Bearer tok-1"
    assert sent.headers["content-type"].startswith("application/json")
    assert json.loads(sent.body) == {"summary": "tq"}
    assert reply == HttpReply(200, {"id": "cal"})


def test_request_json_without_a_body_sends_none(google: FakeGoogle, http: GoogleHttp) -> None:
    """Rules out a body of ``null`` on a GET."""
    http.request_json("GET", google.url + "/events?maxResults=1", "tok", None)
    sent = google.seen[0]
    assert (sent.method, sent.path, sent.body) == ("GET", "/events?maxResults=1", b"")


# --- what is refused --------------------------------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        pytest.param("http://example.invalid/token", id="http-other-host"),
        pytest.param("http://127.0.0.1.example.invalid/token", id="loopback-lookalike-host"),
        pytest.param("ftp://127.0.0.1/token", id="other-scheme"),
    ],
)
def test_a_url_that_is_not_https_or_loopback_is_refused_before_any_connection(
    url: str, http: GoogleHttp, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rules out sending a secret in clear text to another host, and a name lookup first."""

    def no_lookup(*args: object, **kwargs: object) -> None:
        raise AssertionError("a connection was tried")

    monkeypatch.setattr(socket, "getaddrinfo", no_lookup)
    with pytest.raises(InsecureUrlError):
        http.post_form(url, {"token": "t"})
    with pytest.raises(InsecureUrlError):
        http.request_json("GET", url, "t", None)


def test_the_insecure_url_refusal_names_the_program_of_the_client() -> None:
    """Rules out a hard-coded program name, and a reply sent in clear text."""
    client = GoogleHttp(timeout_seconds=2, max_bytes=MAX_BYTES, program="other")
    with pytest.raises(InsecureUrlError) as caught:
        client.post_form("http://example.invalid/token", {})
    assert str(caught.value) == "other refused to send a request to Google without encryption."
    assert caught.value.hint is None
    assert_raised_from_none(caught.value)


def test_a_redirect_is_not_followed(google: FakeGoogle, http: GoogleHttp) -> None:
    """Rules out following a ``Location`` (the token would go to the new address)."""
    google.queue(302, b"", Location=google.url + "/elsewhere")
    reply = http.request_json("GET", google.url + "/start", "tok", None)
    assert reply.status == 302
    assert [seen.path for seen in google.seen] == ["/start"]


# --- what comes back --------------------------------------------------------------------


def test_a_400_with_a_google_error_is_a_reply_not_an_exception(
    google: FakeGoogle, http: GoogleHttp
) -> None:
    """Rules out a 400 raised as an exception, and ``invalid_grant`` taken for no network."""
    google.queue(400, '{"error": "invalid_grant"}')
    assert http.post_form(google.url + "/token", {}) == HttpReply(400, {"error": "invalid_grant"})


def test_an_html_error_page_gives_an_empty_body(google: FakeGoogle, http: GoogleHttp) -> None:
    """Rules out a JSON parse error on a proxy's HTML 502 page."""
    google.queue(502, "<html><body>Bad Gateway</body></html>", Content_Type="text/html")
    assert http.request_json("GET", google.url + "/x", "t", None) == HttpReply(502, {})


@pytest.mark.parametrize(
    "body",
    [
        pytest.param('["a", "b"]', id="json-list"),
        pytest.param('"text"', id="json-string"),
        pytest.param("42", id="json-number"),
        pytest.param('{"error": "invalid_gr', id="truncated-json"),
        pytest.param("", id="empty"),
        pytest.param(b"\xff\xfe\x00", id="not-text"),
    ],
)
def test_a_body_that_is_not_a_json_object_gives_an_empty_body(
    body: str | bytes, google: FakeGoogle, http: GoogleHttp
) -> None:
    """Rules out a list, a scalar or a parse error where a mapping is promised."""
    google.queue(200, body)
    assert http.post_form(google.url + "/x", {}) == HttpReply(200, {})


def test_a_failure_status_with_a_non_object_body_keeps_its_status(
    google: FakeGoogle, http: GoogleHttp
) -> None:
    """Rules out losing the status of a 500 when its body is a list."""
    google.queue(500, "[]")
    assert http.post_form(google.url + "/x", {}) == HttpReply(500, {})


def test_a_body_of_exactly_max_bytes_is_read_whole(google: FakeGoogle) -> None:
    """Passes (boundary guard): the limit itself is accepted."""
    body = json.dumps({"k": "v" * 10})
    google.queue(200, body)
    reply = GoogleHttp(2, len(body), "tq").post_form(google.url + "/x", {})
    assert reply.body == {"k": "v" * 10}


def test_a_body_over_max_bytes_is_cut_short(google: FakeGoogle) -> None:
    """Rules out an unbounded read of a success body (the cut JSON then is no object)."""
    body = json.dumps({"k": "v" * 10})
    google.queue(200, body)
    assert GoogleHttp(2, len(body) - 1, "tq").post_form(google.url + "/x", {}) == HttpReply(200, {})


def test_an_error_body_over_max_bytes_is_cut_short(google: FakeGoogle) -> None:
    """Rules out an unbounded read of an error body (the error-status path of ``http.client``)."""
    body = json.dumps({"error": "invalid_grant", "pad": "p" * 100})
    google.queue(400, body)
    assert GoogleHttp(2, 20, "tq").post_form(google.url + "/x", {}) == HttpReply(400, {})


# --- the network failures ---------------------------------------------------------------


def unreachable_error(call: object) -> GoogleUnreachableError:
    """Run ``call`` and return the ``GoogleUnreachableError`` it raises."""
    assert callable(call)
    with pytest.raises(GoogleUnreachableError) as caught:
        call()
    return caught.value


def assert_raised_from_none(error: BaseException) -> None:
    """Rules out a chained cause that would carry a URL into a traceback or the trace."""
    assert error.__cause__ is None
    assert error.__suppress_context__


def test_a_refused_connection_is_unreachable_from_none(http: GoogleHttp) -> None:
    """Rules out an ``OSError`` from ``http.client`` escaping, and a chained cause."""
    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    url = f"http://127.0.0.1:{probe.getsockname()[1]}/x"
    probe.close()
    assert_raised_from_none(unreachable_error(lambda: http.post_form(url, {})))


def test_no_answer_within_the_timeout_is_unreachable_from_none() -> None:
    """Rules out a wait without a limit, and a ``TimeoutError`` escaping."""
    with raw_server(None) as url:
        client = GoogleHttp(timeout_seconds=1, max_bytes=MAX_BYTES, program="tq")
        assert_raised_from_none(
            unreachable_error(lambda: client.request_json("GET", url, "t", None))
        )


def test_the_unreachable_cause_names_the_timeout_and_the_program_of_the_client() -> None:
    """Rules out a hard-coded timeout or program name, and a missing hint."""
    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    url = f"http://127.0.0.1:{probe.getsockname()[1]}/x"
    probe.close()
    client = GoogleHttp(timeout_seconds=7, max_bytes=MAX_BYTES, program="other")
    error = unreachable_error(lambda: client.post_form(url, {}))
    assert str(error) == (
        "Google could not be reached (no network, or no answer within 7 seconds), "
        "so other is not connected."
    )
    assert error.hint == "check_connection"


def test_a_reply_that_is_not_http_is_unreachable_from_none(http: GoogleHttp) -> None:
    """Rules out an ``http.client.HTTPException`` escaping (bad status line)."""
    with raw_server(b"this is not http\r\n\r\n") as url:
        assert_raised_from_none(unreachable_error(lambda: http.request_json("GET", url, "t", None)))


def test_a_connection_closed_without_a_reply_is_unreachable_from_none(http: GoogleHttp) -> None:
    """Rules out ``RemoteDisconnected`` (an ``HTTPException`` and ``ConnectionError``) escaping."""
    with raw_server(b"") as url:
        assert_raised_from_none(unreachable_error(lambda: http.post_form(url, {})))
