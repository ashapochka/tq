"""Shared pytest setup: layer markers and an isolated data directory."""

import socket
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from support.records_guard import records_kept

# Gherkin step definitions shared by every feature file live in tests/support/.
pytest_plugins = [
    "support.steps_common",
    "support.steps_capture",
    "support.steps_priority",
    "support.steps_due",
    "support.steps_list",
    "support.steps_lifecycle",
    "support.steps_failures",
    "support.steps_command_line",
    "support.steps_purge",
    "support.steps_reminders",
    "support.steps_by_id",
    "support.steps_calendar",  # before steps_trace, which imports from it
    "support.steps_trace",
    "support.steps_calendar_help",
    "support.cli_runner",
    "support.phase_guard",
]

TESTS = Path(__file__).resolve().parent

# Folder name -> marker, so tests need no per-test decorators.
_LAYER_MARKERS = {"unit": "unit", "features": "behavior", "e2e": "e2e"}


def _layer(path: Path) -> str:
    """The layer folder of a test: the second part below tests/ (tests/<area>/<layer>/...).

    A path outside tests/ has no layer (an empty string).
    """
    try:
        parts = path.resolve().relative_to(TESTS).parts
    except ValueError:
        return ""
    return parts[1] if len(parts) > 1 else ""


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark each test with its layer, taken from the folder it lives in."""
    for item in items:
        marker = _LAYER_MARKERS.get(_layer(Path(str(item.fspath))))
        if marker:
            item.add_marker(getattr(pytest.mark, marker))


@pytest.fixture(autouse=True)
def utc_time_zone(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> Iterator[None]:
    """Set the process time zone to UTC for a unit test, then restore it."""
    if _layer(request.path) != "unit":
        yield
        return
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.fixture(autouse=True)
def real_records_unchanged() -> Iterator[tuple[Path, Path]]:
    """Fail a test that changes, adds or removes a file under records/ or docs/.

    The session twin below catches writes made in higher-scoped fixtures.
    """
    with records_kept(TESTS.parent) as folders:
        yield folders


@pytest.fixture(autouse=True, scope="session")
def real_records_unchanged_in_session() -> Iterator[tuple[Path, Path]]:
    """Fail the session when a file under records/ or docs/ changed during it.

    A file a test left changed is reported again here, at the end of the session.
    """
    with records_kept(TESTS.parent, during="the test session") as folders:
        yield folders


def _is_loopback(host: object) -> bool:
    """Whether ``host`` names this machine: 127.x.x.x, ::1 or ``localhost``."""
    return isinstance(host, str) and (
        host == "localhost" or host == "::1" or host.startswith("127.")
    )


@pytest.fixture(autouse=True)
def no_outside_connections(monkeypatch: pytest.MonkeyPatch) -> None:
    """Refuse any ``socket.connect`` to an address that is not loopback (ADR-47 N-2).

    A test that reaches the network fails at once, before any packet leaves. A connection
    to this machine (a fake server on 127.0.0.1) and a Unix socket stay allowed.
    """
    real_connect = socket.socket.connect

    def guarded(self: socket.socket, address: Any) -> None:
        if isinstance(address, tuple) and not _is_loopback(address[0]):
            raise AssertionError(f"a test may not connect outside this machine: {address[0]}")
        real_connect(self, address)

    monkeypatch.setattr(socket.socket, "connect", guarded)


@pytest.fixture(autouse=True)
def data_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point ``XDG_DATA_HOME`` at a temporary directory for every test.

    This guarantees no test ever reads or writes the real ``~/.local/share``.

    Returns:
        The temporary directory used as the data home.
    """
    home = tmp_path / "xdg-data"
    monkeypatch.setenv("XDG_DATA_HOME", str(home))
    return home


@pytest.fixture(autouse=True)
def state_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point ``XDG_STATE_HOME`` at a temporary directory and switch the trace off.

    This guarantees no test writes into the real ``~/.local/state`` (design D7).

    Returns:
        The temporary directory used as the state home.
    """
    home = tmp_path / "xdg-state"
    monkeypatch.setenv("XDG_STATE_HOME", str(home))
    monkeypatch.delenv("TQ_TRACE", raising=False)
    return home
