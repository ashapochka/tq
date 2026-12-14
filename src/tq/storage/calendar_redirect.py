"""Storage layer: the one-request loopback listener of the Google sign-in (ADR-49).

This is the only module of ``src/tq`` that imports ``socket`` or ``select``. A reply is fixed
text and never repeats any part of a request; nothing about a request is printed or kept.
"""

import contextlib
import select
import socket
import time
from types import TracebackType
from urllib.parse import urlsplit

from tq.domain.calendar_auth import SignInResult, read_redirect_target
from tq.domain.calendar_errors import CalendarError
from tq.storage.calendar_failures import os_reason

_HOST = "127.0.0.1"
_END_OF_HEAD = b"\r\n\r\n"
_CHUNK_BYTES = 4096


class RedirectError(CalendarError):
    """The listener could not be opened."""

    def __init__(self, reason: str, program: str) -> None:
        """Write the reason into the whole line.

        Args:
            reason: The operating system's reason, without a full stop.
            program: The program name the line starts with.
        """
        super().__init__(
            f"{program} could not listen for the sign-in on {_HOST} ({reason}), "
            f"so {program} is not connected.",
            "again",
        )


class RedirectListener:
    """A socket on ``127.0.0.1`` that waits for the browser's one real redirect.

    Use it as a context manager so it is closed on every path.
    """

    def __init__(self, max_read_bytes: int, timeout_seconds: int, program: str) -> None:
        """Bind to an OS-given loopback port and start listening.

        Args:
            max_read_bytes: The most bytes read for one request head.
            timeout_seconds: The most time one connection may hold the listener.
            program: The program name the browser pages mention.

        Raises:
            RedirectError: When the socket cannot be bound.
        """
        self._max_read_bytes = max_read_bytes
        self._timeout_seconds = timeout_seconds
        self._program = program
        self._socket = socket.socket()
        try:
            self._socket.bind((_HOST, 0))
            self._socket.listen(1)
        except OSError as error:
            self._socket.close()
            raise RedirectError(os_reason(error), program) from None

    @property
    def port(self) -> int:
        """The port the operating system gave."""
        port: int = self._socket.getsockname()[1]
        return port

    def __enter__(self) -> "RedirectListener":
        """Give the listener itself."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close the socket, whatever ended the block."""
        self.close()

    def close(self) -> None:
        """Close the socket; closing twice is harmless."""
        self._socket.close()

    def wait(self, state: str, terminal_fd: int | None, seconds: float) -> SignInResult:
        """Wait for the redirect, a line on the terminal, or the end of the time.

        The terminal descriptor is watched but never read. When the redirect and the
        terminal are ready together, the redirect is taken first.

        Args:
            state: The state of this sign-in.
            terminal_fd: The terminal's descriptor, or ``None`` to watch the listener alone.
            seconds: How long to wait at most.

        Returns:
            ``code`` or ``refused`` from the browser, ``terminal_line`` when the terminal has
            a line, else ``time_up``.
        """
        deadline = time.monotonic() + seconds
        watched: list[socket.socket | int] = [self._socket]
        if terminal_fd is not None:
            watched.append(terminal_fd)
        while (left := deadline - time.monotonic()) > 0:
            ready, _, _ = select.select(watched, [], [], left)
            if self._socket in ready:
                result = self._serve_one(state)
                if result.kind in ("code", "refused"):
                    return result
            elif ready:
                return SignInResult(kind="terminal_line")
        return SignInResult(kind="time_up")

    def _serve_one(self, state: str) -> SignInResult:
        """Answer one connection; ``unusable`` stands for an ignored request."""
        connection, _ = self._socket.accept()
        with connection:
            result = self._read_request(connection, state)
            if result.kind == "code":
                body = (
                    f"Signed in to {self._program}. "
                    "You can close this tab and return to the terminal."
                )
                _reply(connection, 200, "OK", body)
            elif result.kind == "refused":
                body = (
                    "The sign-in was declined. "
                    f"You can close this tab; {self._program} is not connected."
                )
                _reply(connection, 200, "OK", body)
            else:
                body = f"This is not the sign-in {self._program} is waiting for."
                _reply(connection, 400, "Bad Request", body)
                return SignInResult(kind="unusable")
        return result

    def _read_request(self, connection: socket.socket, state: str) -> SignInResult:
        """Read one request head and judge it; anything not accepted is ``unusable``."""
        ignored = SignInResult(kind="unusable")
        deadline = time.monotonic() + self._timeout_seconds
        data = b"."
        head = b""
        try:
            while data and _END_OF_HEAD not in head and len(head) <= self._max_read_bytes:
                connection.settimeout(max(deadline - time.monotonic(), 0))
                data = connection.recv(_CHUNK_BYTES)
                head += data
        except OSError:
            return ignored
        request_line = head.partition(_END_OF_HEAD)[0].split(b"\r\n")[0]
        parts = request_line.decode("latin-1").split(" ")
        if _END_OF_HEAD not in head or len(parts) != 3 or parts[0] != "GET":
            return ignored
        if len(head.partition(_END_OF_HEAD)[0]) > self._max_read_bytes:
            return ignored
        if urlsplit(parts[1]).path != "/":
            return ignored
        return read_redirect_target(parts[1], state)


def _reply(connection: socket.socket, status: int, reason: str, body: str) -> None:
    """Send one fixed reply; a browser that has gone away is not an error."""
    payload = body.encode("utf-8")
    head = (
        f"HTTP/1.1 {status} {reason}\r\n"
        "Content-Type: text/plain; charset=utf-8\r\n"
        "Cache-Control: no-store\r\n"
        "Connection: close\r\n"
        f"Content-Length: {len(payload)}\r\n\r\n"
    )
    with contextlib.suppress(OSError):
        connection.settimeout(1)
        connection.sendall(head.encode("ascii") + payload)
