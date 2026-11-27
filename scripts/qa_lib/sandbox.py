"""Run ``tq`` commands in a throwaway world: a private data directory, home and zone."""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from qa_lib.expand import expand_ranges
from qa_lib.transcript import Scenario

REPO = Path(__file__).resolve().parents[2]
FORBIDDEN_ENV = {"PATH", "HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"}
FORBIDDEN_PREFIXES = ("UV_", "PYTHON")


class SandboxError(Exception):
    """The sandbox would not be safe or a scenario asks for something it may not."""


def check_location(path: Path) -> None:
    """Refuse a work directory that is, or is inside, the real home directory.

    Args:
        path: Where the sandboxes would be created.

    Raises:
        SandboxError: If the path is the home directory or below it.
    """
    home = Path.home().resolve()
    resolved = path.resolve()
    if resolved == home or home in resolved.parents:
        raise SandboxError(f"{path} is inside the home directory; sandboxes must live elsewhere")


def build_env(root: Path, scenario: Scenario) -> dict[str, str]:
    """The environment for a scenario's commands: private paths, UTC unless the scenario says.

    Raises:
        SandboxError: If the scenario tries to set a variable that isolates the sandbox.
    """
    for key in scenario.env:
        if key in FORBIDDEN_ENV or key.startswith(FORBIDDEN_PREFIXES):
            raise SandboxError(f"a scenario may not set {key}")
    env = {
        "PATH": "/usr/bin:/bin",
        "HOME": str(root / "home"),
        "XDG_DATA_HOME": str(root / "data"),
        "TZ": "UTC",
        "LANG": "C.UTF-8",
    }
    env.update(scenario.env)
    return env


def prepare(scenario: Scenario, data: Path, tq: Path, env: dict[str, str]) -> None:
    """Create the starting state a scenario asks for: its database and permissions.

    Args:
        scenario: The scenario.
        data: The data home (``XDG_DATA_HOME``) to prepare.
        tq: The command under test, used only for ``@db new``.
        env: The environment for that one run.
    """
    data.mkdir(parents=True, exist_ok=True)
    db = data / "tq" / "tq.db"
    if scenario.db in ("v1", "v2"):
        sys.path.insert(0, str(REPO / "tests"))
        from support.old_database import build_version_1_database, build_version_2_database

        build = build_version_1_database if scenario.db == "v1" else build_version_2_database
        build(db)
    elif scenario.db == "corrupt":
        db.parent.mkdir(parents=True, exist_ok=True)
        db.write_text("this is not a database\n")
    elif scenario.db == "new":
        subprocess.run([str(tq), "list"], env=env, capture_output=True, check=False, timeout=60)
    if scenario.readonly:
        _remove_write_permission(data)


def _remove_write_permission(data: Path) -> None:
    """Make the data directory and everything in it read-only."""
    for path in [*data.rglob("*"), data]:
        path.chmod(path.stat().st_mode & ~0o222)


def make_writable(root: Path) -> None:
    """Undo ``@readonly`` so the sandbox can be deleted."""
    for path in [root, *root.rglob("*")]:
        if not path.is_symlink():
            path.chmod(path.stat().st_mode | 0o700)


def destroy(root: Path) -> None:
    """Delete a sandbox, even a read-only one."""
    make_writable(root)
    shutil.rmtree(root, ignore_errors=True)


def run_command(
    text: str,
    tq: Path,
    env: dict[str, str],
    cwd: Path,
    stdin: str | None,
    timeout: float,
    stdout_closed: bool = False,
) -> tuple[int, list[str], list[str]]:
    """Run one scenario command (``tq ...``) without a shell.

    Args:
        text: The command, starting with ``tq``; ``<RANGE:a-b>`` is expanded first.
        stdout_closed: Give the command a standard output whose reader is already gone,
            as in ``tq list | head -0``.

    Returns:
        The exit status and the lines printed to standard output and standard error.

    Raises:
        subprocess.TimeoutExpired: If it does not finish in ``timeout`` seconds.
    """
    words = [str(tq), *shlex.split(expand_ranges(text))[1:]]
    given = stdin if stdin is not None else ""
    if not stdout_closed:
        done = subprocess.run(
            words,
            input=given,
            text=True,
            env=env,
            capture_output=True,
            cwd=cwd,
            timeout=timeout,
            check=False,
        )
        return done.returncode, done.stdout.splitlines(), done.stderr.splitlines()
    reader, writer = os.pipe()
    os.close(reader)  # nobody will ever read what the command writes
    try:
        done = subprocess.run(
            words,
            input=given,
            text=True,
            env=env,
            stdout=writer,
            stderr=subprocess.PIPE,
            cwd=cwd,
            timeout=timeout,
            check=False,
        )
    finally:
        os.close(writer)
    return done.returncode, [], done.stderr.splitlines()
