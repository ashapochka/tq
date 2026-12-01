"""Shared pytest setup: layer markers and an isolated data directory."""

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

# Folder name -> marker, so tests need no per-test decorators.
_LAYER_MARKERS = {"unit": "unit", "features": "behavior", "e2e": "e2e"}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark each test with its layer, taken from the folder it lives in."""
    for item in items:
        parts = Path(str(item.fspath)).parts
        for folder, marker in _LAYER_MARKERS.items():
            if folder in parts:
                item.add_marker(getattr(pytest.mark, marker))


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
