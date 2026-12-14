"""A fake Google on 127.0.0.1: a local HTTP server in a thread that answers what a test queues.

The server records every request it gets, so a test can check the method, the path, the
headers and the body that tq sent. Tests may use ``http.server``; ``src/tq`` may not (ADR-49).
"""

import threading
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import TracebackType


@dataclass
class Seen:
    """One request the fake got."""

    method: str
    path: str
    headers: dict[str, str]
    body: bytes


@dataclass
class Reply:
    """One answer the fake gives."""

    status: int = 200
    body: bytes = b"{}"
    headers: dict[str, str] = field(default_factory=dict)


class FakeGoogle:
    """Answers the queued replies in order; the last one repeats when the queue runs out."""

    def __init__(self) -> None:
        self.seen: list[Seen] = []
        self._replies: list[Reply] = []
        self._routes: dict[tuple[str, str], Reply] = {}
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def _answer(self) -> None:
                length = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(length) if length else b""
                headers = {k.lower(): v for k, v in self.headers.items()}
                fake.seen.append(Seen(self.command, self.path, headers, body))
                reply = fake._next(self.command, self.path)
                self.send_response(reply.status)
                self.send_header("Content-Length", str(len(reply.body)))
                for name, value in reply.headers.items():
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(reply.body)

            do_GET = do_POST = do_DELETE = do_PUT = _answer  # noqa: N815 (http.server's names)

            def log_message(self, format: str, *args: object) -> None:
                """Stay quiet: a test run prints nothing."""

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def route(self, method: str, prefix: str, status: int = 200, body: bytes | str = b"{}") -> None:
        """Answer every ``method`` request whose path starts with ``prefix`` with one reply.

        A later call for the same method and prefix replaces the earlier one; the longest
        matching prefix wins, and the queue of ``queue`` answers what no route matches.
        """
        raw = body.encode() if isinstance(body, str) else body
        self._routes[(method, prefix)] = Reply(status, raw)

    def requests_to(self, method: str, prefix: str) -> list[Seen]:
        """The requests of one method whose path starts with ``prefix``, in order."""
        return [s for s in self.seen if s.method == method and s.path.startswith(prefix)]

    def _routed(self, method: str, path: str) -> Reply | None:
        matches = [
            (len(prefix), reply)
            for (kind, prefix), reply in self._routes.items()
            if kind == method and path.startswith(prefix)
        ]
        return max(matches, key=lambda match: match[0])[1] if matches else None

    def _next(self, method: str = "", path: str = "") -> Reply:
        routed = self._routed(method, path)
        if routed is not None:
            return routed
        if len(self._replies) > 1:
            return self._replies.pop(0)
        return self._replies[0] if self._replies else Reply()

    def queue(self, status: int = 200, body: bytes | str = b"{}", **headers: str) -> None:
        """Add the next answer; ``headers`` keys use underscores for dashes (``Content_Type``)."""
        raw = body.encode() if isinstance(body, str) else body
        named = {k.replace("_", "-"): v for k, v in headers.items()}
        self._replies.append(Reply(status, raw, named))

    @property
    def url(self) -> str:
        """The base address, ``http://127.0.0.1:<port>``."""
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def __enter__(self) -> "FakeGoogle":
        self._thread.start()
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join()
