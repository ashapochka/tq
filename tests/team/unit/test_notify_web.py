"""``web.request`` maps protocol errors from a raw socket server (D2, D11 item 2)."""

import socket
import threading
from collections.abc import Iterator
from contextlib import contextmanager

import pytest

from notify_lib.settings import NotifierError
from notify_lib.web import request

SECRET = "bot123:SECRETTOKEN"


@contextmanager
def raw_server(answer: bytes) -> Iterator[str]:
    """Answer the first connection with ``answer`` as it is, then close it."""
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)

    def serve() -> None:
        connection, _ = listener.accept()
        with connection:
            connection.settimeout(5)
            seen = b""
            while b"\r\n\r\n" not in seen:
                chunk = connection.recv(4096)
                if not chunk:
                    break
                seen += chunk
            connection.sendall(answer)

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{listener.getsockname()[1]}/bot{SECRET}/sendMessage"
    finally:
        thread.join(timeout=10)
        listener.close()


def failure(url: str) -> NotifierError:
    with pytest.raises(NotifierError) as error:
        request(url, data=None, headers={}, timeout=5, service="Telegram")
    assert error.value.__cause__ is None
    assert error.value.__context__ is None or error.value.__suppress_context__
    assert SECRET not in str(error.value)
    assert "127.0.0.1" not in str(error.value)
    return error.value


def test_a_bad_status_line_is_a_protocol_error_without_the_url() -> None:
    with raw_server(b"garbage\r\n") as url:
        error = failure(url)
    assert str(error) == "Telegram could not be reached: BadStatusLine"


def test_a_body_shorter_than_its_content_length_is_a_protocol_error() -> None:
    answer = b"HTTP/1.1 200 OK\r\nContent-Length: 100\r\n\r\nshort"
    with raw_server(answer) as url:
        error = failure(url)
    assert str(error) == "Telegram could not be reached: IncompleteRead"


def test_an_http_error_whose_body_is_cut_short_is_a_protocol_error() -> None:
    answer = b"HTTP/1.1 500 Oops\r\nContent-Length: 100\r\n\r\nshort"
    with raw_server(answer) as url:
        error = failure(url)
    assert str(error) == "Telegram could not be reached: IncompleteRead"
