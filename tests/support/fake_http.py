"""A small local HTTP server that records requests and answers as told.

It stands in for Telegram and healthchecks.io: the code under test gets its address
through the settings, so no test reaches the network.
"""

import threading
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


@dataclass
class Recorded:
    """One request the server received."""

    method: str
    path: str
    headers: dict[str, str]
    body: bytes


class FakeServer:
    """Answers each request with the next queued ``(status, body)``.

    With nothing queued it answers 200 with ``{"ok": true}``.
    """

    def __init__(self) -> None:
        self.requests: list[Recorded] = []
        self.answers: list[tuple[int, bytes] | None] = []
        self.release = threading.Event()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.server.daemon_threads = True

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def queue(self, status: int, body: bytes = b"{}") -> None:
        """Answer the next unanswered request with this status and body."""
        self.answers.append((status, body))

    def never_answer(self) -> None:
        """Hold the next request open until the server closes."""
        self.answers.append(None)

    def _handler(self) -> type[BaseHTTPRequestHandler]:
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def _serve(self) -> None:
                length = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(length)
                headers = {k.lower(): v for k, v in self.headers.items()}
                outer.requests.append(Recorded(self.command, self.path, headers, body))
                answer = outer.answers.pop(0) if outer.answers else (200, b'{"ok": true}')
                if answer is None:
                    outer.release.wait(30)
                    return
                self.send_response(answer[0])
                self.send_header("Content-Length", str(len(answer[1])))
                self.end_headers()
                self.wfile.write(answer[1])

            # http.server looks these names up by the method; the spelling is its API.
            do_GET = do_POST = _serve  # noqa: N815

            def log_message(self, format: str, *args: Any) -> None:
                """Keep the test output quiet."""

        return Handler


@contextmanager
def fake_server() -> Iterator[FakeServer]:
    """Run a ``FakeServer`` in a thread for the length of the block."""
    fake = FakeServer()
    thread = threading.Thread(
        target=lambda: fake.server.serve_forever(poll_interval=0.05), daemon=True
    )
    thread.start()
    try:
        yield fake
    finally:
        fake.release.set()
        fake.server.shutdown()
        fake.server.server_close()
        thread.join()
