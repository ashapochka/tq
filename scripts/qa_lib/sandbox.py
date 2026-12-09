"""Build a throwaway world for ``tq`` commands: a private data directory, home and zone.

Running one command is in ``qa_lib.process``.
"""

from __future__ import annotations

import shutil
import sqlite3
import subprocess
from pathlib import Path

from qa_lib.fake_powershell import install_fake_powershell
from qa_lib.locations import SandboxError, database_path
from qa_lib.model import Scenario
from qa_lib.old_database import build_version_1_database, build_version_2_database
from qa_lib.seeding import damage, make_tasks

FORBIDDEN_ENV = {"PATH", "HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"}
FORBIDDEN_PREFIXES = ("UV_", "PYTHON", "QA_")  # QA_: only @advance and @clock set the clock
NEWER_SCHEMA_VERSION = 1000
"""The user_version of the @db newer database: far above any version tq has made."""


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


def data_home(root: Path, scenario: Scenario) -> Path:
    """Where a scenario's XDG_DATA_HOME points.

    ``root / "data"``; for @data-under-mnt, ``/mnt/tq-qa-<root's name>``, a path that does
    not exist and that an ordinary user cannot create (``/mnt`` is owned by root); for
    @data-link-to-mnt, ``root / "data-link"``, a link to that same path.
    """
    if scenario.data_under_mnt:
        return mnt_location(root)
    if scenario.data_link_to_mnt:
        return root / "data-link"
    return root / "data"


def mnt_location(root: Path) -> Path:
    """The path under ``/mnt`` that belongs to the sandbox ``root``; nothing makes it."""
    return Path("/mnt") / f"tq-qa-{root.name}"


def build_env(
    root: Path,
    data: Path,
    settings: dict[str, str],
    clock_offset: int = 0,
    clock_at: int | None = None,
) -> dict[str, str]:
    """The environment for one command: private paths, UTC, the fake clock, then ``settings``.

    The fake-powershell folder ``root / "bin"`` must exist before this runs (call
    ``add_fake_powershell`` first), or the fake is not put on ``PATH``. Above 0,
    ``clock_offset`` is how many seconds ahead the fake clock runs; ``clock_at`` pins it to
    that Unix instant plus the offset.

    Raises:
        SandboxError: If ``settings`` sets a variable that isolates the sandbox.
    """
    for key in settings:
        if key in FORBIDDEN_ENV or key.startswith(FORBIDDEN_PREFIXES):
            raise SandboxError(f"a scenario may not set {key}")
    env = {
        "PATH": "/usr/bin:/bin",
        "HOME": str(root / "home"),
        "XDG_DATA_HOME": str(data),
        "TZ": "UTC",
        "LANG": "C.UTF-8",
    }
    if (root / "bin").is_dir():  # the fake powershell.exe of @fake-powershell
        env["PATH"] = f"{root / 'bin'}:{env['PATH']}"
    if clock_at is not None:
        env["QA_CLOCK_AT_SECONDS"] = str(clock_at + clock_offset)
    elif clock_offset > 0:
        env["QA_CLOCK_OFFSET_SECONDS"] = str(clock_offset)
    env.update(settings)
    return env


def prepare(scenario: Scenario, data: Path, tq: Path, env: dict[str, str]) -> None:
    """Create the starting state a scenario asks for: its database and permissions.

    For @data-under-mnt it creates nothing at all; for @data-link-to-mnt only a link to a
    path under /mnt that does not exist (nothing is ever created there).

    Args:
        scenario: The scenario.
        data: The data home (``XDG_DATA_HOME``) to prepare.
        tq: The command under test, used for ``@db`` kinds that run it.
        env: The environment for that one run.
    """
    if scenario.data_under_mnt:
        return
    if scenario.data_link_to_mnt:
        data.symlink_to(mnt_location(data.parent))
        return
    data.mkdir(parents=True, exist_ok=True)
    if scenario.db is not None:
        _make_database(scenario, database_path(data), tq, env)
    if scenario.readonly:
        _remove_write_permission(data)
    if scenario.noenter:
        data.chmod(0o600)


def _make_database(scenario: Scenario, db: Path, tq: Path, env: dict[str, str]) -> None:
    """Make the database of ``@db <kind>`` at ``db``."""
    if scenario.db == "new":
        subprocess.run([str(tq), "list"], env=env, capture_output=True, check=False, timeout=60)
    elif scenario.db == "tasks":
        make_tasks(db, tq, env, scenario.db_tasks)
    elif scenario.db == "damaged":
        damage(db, tq, env)
    else:
        _make_file(str(scenario.db), db)


def _make_file(kind: str, db: Path) -> None:
    """Make the database file of a kind that ``tq`` does not make itself."""
    db.parent.mkdir(parents=True, exist_ok=True)
    if kind == "v1":
        build_version_1_database(db)
    elif kind == "v2":
        build_version_2_database(db)
    elif kind == "corrupt":
        db.write_text("this is not a database\n")
    elif kind == "empty":
        db.write_bytes(b"")
    elif kind == "newer":
        connection = sqlite3.connect(db)
        try:
            connection.execute(f"PRAGMA user_version = {NEWER_SCHEMA_VERSION}")
        finally:
            connection.close()
    else:  # directory
        db.mkdir()


def created_under_mnt(scenario: Scenario, data: Path) -> str | None:
    """For @data-under-mnt: say so if ``data`` exists after the commands, else None.

    Nothing under /mnt is ever deleted.
    """
    if (scenario.data_under_mnt or scenario.data_link_to_mnt) and data.exists():
        target = data.readlink() if data.is_symlink() else data
        return f"tq created {target}, which is under /mnt"
    return None


def add_fake_powershell(root: Path, scenario: Scenario) -> None:
    """For @fake-powershell: put the fake ``powershell.exe`` in ``root / "bin"``.

    Call it before ``build_env``: that function puts the folder on ``PATH`` only if it exists.
    """
    if scenario.fake_powershell is not None:
        install_fake_powershell(root / "bin", scenario.fake_powershell)


def _remove_write_permission(data: Path) -> None:
    """Make the data directory and everything in it read-only."""
    for path in [*data.rglob("*"), data]:
        path.chmod(path.stat().st_mode & ~0o222)


def make_writable(root: Path) -> None:
    """Undo ``@readonly`` and ``@noenter`` so the sandbox can be deleted."""
    for path in [root, *root.rglob("*")]:
        if not path.is_symlink():
            path.chmod(path.stat().st_mode | 0o700)


def destroy(root: Path) -> None:
    """Delete a sandbox, even a read-only one."""
    make_writable(root)
    shutil.rmtree(root, ignore_errors=True)
