"""Fakes for the calendar service tests: a listener that answers what a test scripts, and a clock.

The clock moves only when a scripted step of the listener says time passed, so no test waits.
"""

import io
import os
import socket
from dataclasses import dataclass, field
from types import TracebackType
from typing import Literal

from tq.domain.calendar_auth import SignInResult
from tq.storage.calendar_redirect import RedirectListener


class FakeClock:
    """A monotonic clock that a test moves by hand."""

    def __init__(self, now: float = 1000.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now


@dataclass
class Step:
    """One answer of the fake listener, and how many seconds passed while it waited."""

    result: SignInResult
    takes: float = 0.0


@dataclass
class Waited:
    """What the listener's ``wait`` was called with."""

    state: str
    terminal_fd: int | None
    seconds: float


class FakeListener:
    """Stands for ``RedirectListener``: answers its steps in order and records each wait."""

    port = 40123

    def __init__(self, clock: FakeClock, *steps: Step) -> None:
        self._clock = clock
        self._steps = list(steps)
        self.waits: list[Waited] = []
        self.closed = False

    def wait(self, state: str, terminal_fd: int | None, seconds: float) -> SignInResult:
        self.waits.append(Waited(state, terminal_fd, seconds))
        step = self._steps.pop(0)
        self._clock.now += step.takes
        return step.result

    def close(self) -> None:
        self.closed = True

    def __enter__(self) -> "FakeListener":
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.close()


class Terminal:
    """The pasted lines a user types, and a count of the times tq asked again."""

    def __init__(self, *lines: str | None) -> None:
        self._lines = list(lines)
        self.reads = 0
        self.asked_again = 0

    def read_line(self) -> str | None:
        self.reads += 1
        return self._lines.pop(0)

    def ask_again(self) -> None:
        self.asked_again += 1


@dataclass
class Page:
    """What the real listener answered to one scripted request of the browser."""

    status: int
    body: str


@dataclass
class SignInScript:
    """What the browser and the user do while a connect waits.

    ``requests`` are the browser's request targets, sent in order before the wait begins;
    ``pasted`` are the lines the user pastes. ``<state>``, ``<port>`` and ``<code>``-like
    placeholders are filled when the wait begins, since tq makes the state at run time.
    """

    requests: list[str] = field(default_factory=list)
    pasted: list[str] = field(default_factory=list)
    ending: Literal["answer", "time_up", "interrupt"] = "answer"
    state: str = ""
    port: int = 0
    pages: list[Page] = field(default_factory=list)

    def fill(self, text: str) -> str:
        """Put this sign-in's state and port into a scripted text."""
        return text.replace("<state>", self.state).replace("<port>", str(self.port))


class PastedInput(io.StringIO):
    """Standard input that has a file descriptor which is ready once for each pasted line."""

    def __init__(self, script: SignInScript) -> None:
        super().__init__("")
        self._script = script
        self._lines = list(script.pasted)
        self._read_end, self._write_end = os.pipe()
        os.write(self._write_end, b"x" * len(self._lines))
        self._pipe_open = True

    def fileno(self) -> int:
        return self._read_end

    def readline(self, size: int = -1, /) -> str:
        os.read(self._read_end, 1)
        return self._script.fill(self._lines.pop(0)) + "\n"

    def close(self) -> None:
        if self._pipe_open:
            self._pipe_open = False
            os.close(self._read_end)
            os.close(self._write_end)
        super().close()


class ScriptedListener:
    """The real loopback listener, with a scripted browser and a scripted end of the wait."""

    def __init__(self, real: RedirectListener, script: SignInScript) -> None:
        self._real = real
        self._script = script
        self._sockets: list[socket.socket] = []
        script.port = real.port

    @property
    def port(self) -> int:
        return self._real.port

    def wait(self, state: str, terminal_fd: int | None, seconds: float) -> SignInResult:
        self._script.state = state
        if self._script.ending == "interrupt":
            raise KeyboardInterrupt
        if self._script.ending == "time_up":
            return SignInResult(kind="time_up")
        for target in self._script.requests:
            self._send(self._script.fill(target))
        self._script.requests = []
        return self._real.wait(state, terminal_fd, seconds)

    def _send(self, target: str) -> None:
        connection = socket.create_connection(("127.0.0.1", self._real.port))
        connection.sendall(f"GET {target} HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n".encode())
        self._sockets.append(connection)

    def close(self) -> None:
        for connection in self._sockets:
            self._script.pages.append(_read_page(connection))
        self._sockets = []
        self._real.close()

    def __enter__(self) -> "ScriptedListener":
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.close()


def _read_page(connection: socket.socket) -> Page:
    """Read what the listener answered on one scripted connection, then close it."""
    raw = b""
    with connection:
        connection.settimeout(2)
        try:
            while chunk := connection.recv(4096):
                raw += chunk
        except OSError:
            pass
    head, _, body = raw.partition(b"\r\n\r\n")
    words = head.split(b" ", 2)
    status = int(words[1]) if len(words) > 1 else 0
    return Page(status, body.decode("utf-8"))
