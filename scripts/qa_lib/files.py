"""Finding and loading the QA files, and installing the command under test."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from qa_lib.locations import SandboxError
from qa_lib.model import Scenario, ScenarioError
from qa_lib.transcript import parse_scenarios

# The installed copy waits this long for a lock; the scenarios hold write locks for longer.
QA_BUSY_TIMEOUT_SECONDS = 2


def load_scenarios(qa_dir: Path) -> list[Scenario]:
    """Read every scenario file under ``qa_dir/scenarios``, in file-name order.

    Raises:
        ScenarioError: If a file is malformed, or an ID appears in two files.
    """
    scenarios: list[Scenario] = []
    seen: dict[str, str] = {}
    for path in sorted((qa_dir / "scenarios").glob("*.md")):
        for scenario in parse_scenarios(path.read_text(encoding="utf-8"), path.name):
            if scenario.id in seen:
                raise ScenarioError(
                    f"{path.name}:{scenario.line}: duplicate scenario ID {scenario.id} "
                    f"(also in {seen[scenario.id]})"
                )
            seen[scenario.id] = path.name
            scenarios.append(scenario)
    return scenarios


def install_tq(repo: Path, root: Path) -> Path:
    """Install the working tree as a tool in a throwaway directory, as a user would.

    The copy also gets the fake clock and a shortened busy timeout.

    Args:
        repo: The project directory.
        root: A new empty directory to hold the tool.

    Returns:
        The path of the installed ``tq`` executable.

    Raises:
        SandboxError: If the installed tool has not exactly one ``site-packages`` folder.
    """
    env = {**os.environ, "UV_TOOL_DIR": str(root / "tools"), "UV_TOOL_BIN_DIR": str(root / "bin")}
    subprocess.run(
        ["uv", "tool", "install", "--quiet", "--force", "."],
        cwd=repo,
        env=env,
        check=True,
        capture_output=True,
    )
    folders = list((root / "tools" / "tq" / "lib").glob("python*/site-packages"))
    if len(folders) != 1:
        raise SandboxError(
            f"{root}: expected one site-packages folder in the installed tool, found {len(folders)}"
        )
    install_clock_shim(folders[0])
    shorten_busy_timeout(folders[0])
    return root / "bin" / "tq"


def shorten_busy_timeout(site_packages: Path) -> None:
    """Make the installed copy's busy timeout ``QA_BUSY_TIMEOUT_SECONDS``, so QA locks outlast it.

    Raises:
        SandboxError: If the installed ``tq/config.toml`` is missing or has not exactly one
            ``busy_timeout_seconds`` line.
    """
    config = site_packages / "tq" / "config.toml"
    if not config.is_file():
        raise SandboxError(f"{config} does not exist")
    lines = config.read_text(encoding="utf-8").splitlines(keepends=True)
    found = [i for i, line in enumerate(lines) if line.startswith("busy_timeout_seconds")]
    if len(found) != 1:
        raise SandboxError(f"{config}: expected one busy_timeout_seconds line, found {len(found)}")
    lines[found[0]] = (
        f"busy_timeout_seconds = {QA_BUSY_TIMEOUT_SECONDS}"
        "  # shortened by the QA runner (qa/README.md)\n"
    )
    config.write_text("".join(lines), encoding="utf-8")


def install_clock_shim(site_packages: Path) -> None:
    """Copy the fake clock into ``site_packages`` and make every Python start apply it."""
    shim = Path(__file__).with_name("clock_shim.py")
    (site_packages / "qa_clock_shim.py").write_text(shim.read_text("utf-8"), encoding="utf-8")
    (site_packages / "qa_clock_shim.pth").write_text(
        "import os, qa_clock_shim; qa_clock_shim.apply(os.environ)\n", encoding="utf-8"
    )
