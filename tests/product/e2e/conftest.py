"""End-to-end fixtures: the real command, installed the way a user installs it."""

import os
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="session")
def tq_executable(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Install the project with ``uv tool install`` into a throwaway tool directory.

    Returns:
        The path of the installed ``tq`` executable.
    """
    root = tmp_path_factory.mktemp("uv-tool")
    env = {**os.environ, "UV_TOOL_DIR": str(root / "tools"), "UV_TOOL_BIN_DIR": str(root / "bin")}
    subprocess.run(
        ["uv", "tool", "install", "--quiet", "."],
        cwd=REPO,
        env=env,
        check=True,
        capture_output=True,
    )
    executable = root / "bin" / "tq"
    assert executable.exists(), "uv tool install did not produce a tq executable"
    return executable


@pytest.fixture
def tq_env(data_home: Path, tmp_path: Path) -> dict[str, str]:
    """A minimal environment for running ``tq``: private data and state homes, UTC time.

    ``TQ_TRACE`` is left out, so no run writes a trace unless its test adds the variable.
    """
    return {
        "PATH": os.environ["PATH"],
        "HOME": str(tmp_path),
        "XDG_DATA_HOME": str(data_home),
        "XDG_STATE_HOME": str(tmp_path / "xdg-state"),
        "TZ": "UTC",
    }


@pytest.fixture
def tq(
    tq_executable: Path, tq_env: dict[str, str]
) -> Callable[..., subprocess.CompletedProcess[str]]:
    """Return a function that runs the installed ``tq`` and captures its output."""

    def run(*args: str, stdin: str = "", env: dict[str, str] | None = None):
        return subprocess.run(
            [str(tq_executable), *args],
            input=stdin,
            capture_output=True,
            text=True,
            env=env or tq_env,
            timeout=60,
            check=False,
        )

    return run
