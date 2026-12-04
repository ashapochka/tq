"""Shared pytest setup: layer markers and an isolated data directory."""

import time
from collections.abc import Iterator
from pathlib import Path

import pytest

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
    "support.cli_runner",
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
def data_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point ``XDG_DATA_HOME`` at a temporary directory for every test.

    This guarantees no test ever reads or writes the real ``~/.local/share``.

    Returns:
        The temporary directory used as the data home.
    """
    home = tmp_path / "xdg-data"
    monkeypatch.setenv("XDG_DATA_HOME", str(home))
    return home
