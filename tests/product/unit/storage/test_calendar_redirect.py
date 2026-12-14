"""The loopback listener of the sign-in on real sockets (ADR-49 rules 2 and 3a)."""

import errno
import os
import socket
import threading
from dataclasses import dataclass

import pytest

from tq.domain.calendar_auth import SignInResult
from tq.domain.calendar_errors import CalendarError
from tq.storage.calendar_redirect import RedirectError, RedirectListener

STATE = "state-" + "s" * 10
MAX_READ = 512
SIGNED_IN = "Signed in to tq. You can close this tab and return to the terminal."
DECLINED = "The sign-in was declined. You can close this tab; tq is not connected."
IGNORED = "This is not the sign-in tq is waiting for."


@dataclass
class Page:
    """A reply as the browser sees it."""

    status: int
    headers: dict[str, str]
    body: str


def parse_page(raw: bytes) -> Page:
    head, _, body = raw.partition(b"\r\n\r\n")
    lines = head.decode().split("\r\n")
    headers = {k.lower(): v for k, v in (line.split(": ", 1) for line in lines[1:])}
    return Page(int(lines[0].split()[1]), headers, body.decode())


def get(target: str) -> bytes:
    return f"GET {target} HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n".encode()


class Visitor:
    """A browser in a thread: sends each request in turn and keeps each reply."""

    def __init__(self, port: int, *requests: bytes) -> None:
        self.pages: list[Page] = []
        self._thread = threading.Thread(target=self._run, args=(port, requests), daemon=True)
        self._thread.start()

    def _run(self, port: int, requests: tuple[bytes, ...]) -> None:
        for request in requests:
            sock = socket.socket()
            sock.settimeout(10)
            try:
                sock.connect(("127.0.0.1", port))
                sock.sendall(request)
                raw = b""
                while chunk := sock.recv(4096):
                    raw += chunk
            finally:
                sock.close()
            self.pages.append(parse_page(raw))

    def finish(self) -> list[Page]:
        self._thread.join(15)
        assert not self._thread.is_alive()
        return self.pages


def refused(port: int, host: str = "127.0.0.1") -> bool:
    sock = socket.socket()
    sock.settimeout(2)
    try:
        sock.connect((host, port))
    except ConnectionRefusedError:
        return True
    finally:
        sock.close()
    return False


# --- the accepted requests --------------------------------------------------------------


def test_the_redirect_with_a_code_gives_the_code_and_the_fixed_page(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Rules out a lost code, a page that repeats the request, a status other than 200 and
    any output about the request."""
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        visitor = Visitor(listener.port, get(f"/?state={STATE}&code=the-code"))
        result = listener.wait(STATE, None, 10)
    (page,) = visitor.finish()
    assert result == SignInResult(kind="code", code="the-code")
    assert page.status == 200
    assert page.body == SIGNED_IN
    assert page.headers["content-type"] == "text/plain; charset=utf-8"
    assert page.headers["cache-control"] == "no-store"
    assert page.headers["connection"] == "close"
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "")


def test_a_refusal_from_google_ends_the_wait_with_the_declined_page() -> None:
    """Rules out a refusal that is ignored or answered with the success page."""
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        visitor = Visitor(listener.port, get(f"/?state={STATE}&error=access_denied"))
        result = listener.wait(STATE, None, 10)
    (page,) = visitor.finish()
    assert result == SignInResult(kind="refused", error="access_denied")
    assert page.body == DECLINED


# --- the ignored requests ---------------------------------------------------------------


@pytest.mark.parametrize(
    "request_bytes",
    [
        pytest.param(b"POST /?state=" + STATE.encode() + b"&code=c HTTP/1.1\r\n\r\n", id="post"),
        pytest.param(get(f"/favicon.ico?state={STATE}&code=c"), id="other-path"),
        pytest.param(get("/?state=another&code=c"), id="wrong-state"),
        pytest.param(get("/?code=c"), id="missing-state"),
        pytest.param(b"not an http request\r\n\r\n", id="malformed-head"),
        pytest.param(b"GET /" + b"a" * (MAX_READ + 100), id="oversized-head"),
    ],
)
def test_an_ignored_request_gets_the_fixed_400_and_the_wait_goes_on(request_bytes: bytes) -> None:
    """Rules out ending the wait on a stray request, a reply other than the fixed 400, and a
    reply that echoes any part of the request."""
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        visitor = Visitor(listener.port, request_bytes)
        result = listener.wait(STATE, None, 1.5)
    (page,) = visitor.finish()
    assert result == SignInResult(kind="time_up")
    assert (page.status, page.body) == (400, IGNORED)
    assert page.headers["content-type"] == "text/plain; charset=utf-8"
    assert page.headers["cache-control"] == "no-store"
    assert page.headers["connection"] == "close"


def test_a_head_over_the_limit_that_ends_in_the_same_chunk_is_ignored() -> None:
    """Covers calendar_redirect.py:159. Rules out accepting a valid redirect whose head is
    longer than ``max_read_bytes`` because its end arrived in the chunk that crossed it."""
    padding = "p" * (MAX_READ + 50)
    request = get(f"/?state={STATE}&code=c&pad={padding}")
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        visitor = Visitor(listener.port, request)
        result = listener.wait(STATE, None, 1.5)
    (page,) = visitor.finish()
    assert result == SignInResult(kind="time_up")
    assert (page.status, page.body) == (400, IGNORED)


def test_a_real_redirect_after_an_ignored_request_still_arrives() -> None:
    """Rules out a listener that stops at its first request."""
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        visitor = Visitor(
            listener.port, get("/favicon.ico"), get(f"/?state={STATE}&code=late-code")
        )
        result = listener.wait(STATE, None, 10)
    pages = visitor.finish()
    assert result == SignInResult(kind="code", code="late-code")
    assert [page.status for page in pages] == [400, 200]


def test_an_idle_connection_is_answered_400_after_the_timeout() -> None:
    """Rules out a connection that holds the listener past ``timeout_seconds``."""
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        visitor = Visitor(listener.port, b"")
        result = listener.wait(STATE, None, 3)
    (page,) = visitor.finish()
    assert result == SignInResult(kind="time_up")
    assert (page.status, page.body) == (400, IGNORED)


# --- the wait ---------------------------------------------------------------------------


def test_nothing_arriving_ends_the_wait_with_time_up() -> None:
    """Rules out a wait that outlives ``seconds``."""
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        assert listener.wait(STATE, None, 0.2) == SignInResult(kind="time_up")


def test_a_line_on_the_terminal_ends_the_wait_and_is_not_read() -> None:
    """Rules out the listener reading (and so losing) the pasted line the service must read."""
    read_end, write_end = os.pipe()
    try:
        os.write(write_end, b"pasted\n")
        with RedirectListener(MAX_READ, 1, "tq") as listener:
            result = listener.wait(STATE, read_end, 10)
        assert result == SignInResult(kind="terminal_line")
        assert os.read(read_end, 100) == b"pasted\n"
    finally:
        os.close(read_end)
        os.close(write_end)


def test_the_redirect_comes_first_when_the_terminal_is_ready_too() -> None:
    """Rules out the terminal winning a tie (a paste finished with the browser's redirect)."""
    read_end, write_end = os.pipe()
    try:
        os.write(write_end, b"pasted\n")
        with RedirectListener(MAX_READ, 1, "tq") as listener, socket.socket() as browser:
            # The redirect waits in the kernel backlog before ``wait`` starts, so both are ready.
            browser.settimeout(10)
            browser.connect(("127.0.0.1", listener.port))
            browser.sendall(get(f"/?state={STATE}&code=both"))
            result = listener.wait(STATE, read_end, 10)
            reply = b""
            while chunk := browser.recv(4096):
                reply += chunk
        assert result == SignInResult(kind="code", code="both")
        assert parse_page(reply).status == 200
        assert os.read(read_end, 100) == b"pasted\n"
    finally:
        os.close(read_end)
        os.close(write_end)


def test_a_quiet_terminal_does_not_end_the_wait() -> None:
    """Rules out reading a descriptor that has no line as one."""
    read_end, write_end = os.pipe()
    try:
        with RedirectListener(MAX_READ, 1, "tq") as listener:
            assert listener.wait(STATE, read_end, 0.2) == SignInResult(kind="time_up")
    finally:
        os.close(read_end)
        os.close(write_end)


# --- binding and closing ----------------------------------------------------------------


def test_it_listens_on_loopback_only_at_an_os_given_port() -> None:
    """Rules out ``0.0.0.0`` (another loopback address would then connect) and a fixed port."""
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        port = listener.port
        assert port > 0
        assert not refused(port, "127.0.0.1")
        assert refused(port, "127.0.0.2")


def test_closing_frees_the_port() -> None:
    """Rules out a socket left open after ``close``."""
    listener = RedirectListener(MAX_READ, 1, "tq")
    port = listener.port
    listener.close()
    assert refused(port)


def test_leaving_the_with_block_by_an_error_closes_it() -> None:
    """Rules out a leak on the error paths (a refusal, Ctrl-C)."""
    ports: list[int] = []

    def interrupted() -> None:
        with RedirectListener(MAX_READ, 1, "tq") as listener:
            ports.append(listener.port)
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        interrupted()
    assert refused(ports[0])


def test_closing_twice_is_harmless() -> None:
    """Passes (boundary guard): a path that closes twice (the block and the service)."""
    listener = RedirectListener(MAX_READ, 1, "tq")
    listener.close()
    listener.close()


def test_a_failed_bind_is_a_refusal_with_the_reason_from_none(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rules out an ``OSError`` escaping, or a chained cause that carries the address."""

    def no_bind(self: socket.socket, address: object) -> None:
        raise OSError(errno.EACCES, os.strerror(errno.EACCES))

    monkeypatch.setattr(socket.socket, "bind", no_bind)
    with pytest.raises(RedirectError) as caught:
        RedirectListener(MAX_READ, 1, "tq")
    assert str(caught.value) == (
        "tq could not listen for the sign-in on 127.0.0.1 (Permission denied), "
        "so tq is not connected."
    )
    assert caught.value.__cause__ is None
    assert caught.value.__suppress_context__


def test_a_failed_bind_without_an_errno_gives_the_errors_own_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rules out the fixed "unknown error" reason for an ``OSError`` with no errno (F-05)."""

    def no_bind(self: socket.socket, address: object) -> None:
        raise OSError("odd failure")

    monkeypatch.setattr(socket.socket, "bind", no_bind)
    with pytest.raises(RedirectError) as caught:
        RedirectListener(MAX_READ, 1, "tq")
    assert "(odd failure)" in str(caught.value)


def test_the_error_writes_its_reason_into_the_line() -> None:
    """C7: rules out a message that drops the reason, or a missing hint to run connect again."""
    error = RedirectError("Address already in use", "tq")
    assert isinstance(error, CalendarError)
    assert str(error) == (
        "tq could not listen for the sign-in on 127.0.0.1 (Address already in use), "
        "so tq is not connected."
    )
    assert error.hint == "again"


def test_the_error_names_the_program_it_is_given() -> None:
    """Rules out a hard-coded program name in the bind-failure line."""
    assert str(RedirectError("Address already in use", "other")) == (
        "other could not listen for the sign-in on 127.0.0.1 (Address already in use), "
        "so other is not connected."
    )


def test_the_pages_name_the_program_the_listener_is_given() -> None:
    """Rules out a hard-coded program name in the three browser pages."""
    with RedirectListener(MAX_READ, 1, "other") as listener:
        ok = Visitor(listener.port, get(f"/?state={STATE}&code=c"))
        listener.wait(STATE, None, 10)
    (page,) = ok.finish()
    assert page.body == SIGNED_IN.replace("tq", "other")
    with RedirectListener(MAX_READ, 1, "other") as listener:
        declined = Visitor(listener.port, get(f"/?state={STATE}&error=access_denied"))
        listener.wait(STATE, None, 10)
    (page,) = declined.finish()
    assert page.body == DECLINED.replace("tq", "other")
    with RedirectListener(MAX_READ, 1, "other") as listener:
        ignored = Visitor(listener.port, get("/?code=c"))
        listener.wait(STATE, None, 1.5)
    (page,) = ignored.finish()
    assert page.body == IGNORED.replace("tq", "other")


def test_the_declined_page_has_status_200_and_the_three_headers() -> None:
    """Rules out a declined page with another status or a missing header."""
    with RedirectListener(MAX_READ, 1, "tq") as listener:
        visitor = Visitor(listener.port, get(f"/?state={STATE}&error=access_denied"))
        listener.wait(STATE, None, 10)
    (page,) = visitor.finish()
    assert page.status == 200
    assert page.headers["content-type"] == "text/plain; charset=utf-8"
    assert page.headers["cache-control"] == "no-store"
    assert page.headers["connection"] == "close"
