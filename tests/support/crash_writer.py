"""Test helpers: kill a program at an awkward moment inside a database transaction.

Each helper starts a child process that opens the real store and arranges to
pause *inside* a transaction, prints ``ready``, and sleeps. The parent then
kills it with SIGKILL: no cleanup, no commit. That is exactly what the storage
layer must survive.

* ``kill_writer_mid_transaction``: pause between INSERT and COMMIT of ``add``
  (a temporary trigger on the child's own connection does the pausing).
* ``kill_migration_midway``: pause inside the schema upgrade, after the new
  column exists but before the schema version is bumped.

These are white-box on purpose: they use ``TaskStore._connection`` and the text
of the SQL the store runs.
"""

import os
import select
import subprocess
import sys
import time
from datetime import UTC, datetime

READY_TIMEOUT_SECONDS = 30


def kill_writer_mid_transaction(title: str = "second") -> None:
    """Run a writer that adds ``title`` in a child process and SIGKILL it inside its transaction.

    The data directory is taken from ``XDG_DATA_HOME`` in the environment.

    Raises:
        RuntimeError: If the child dies or hangs before reaching the pause.
    """
    _run_child_and_kill("--writer-child", title)


def kill_migration_midway() -> None:
    """Open the store in a child process and SIGKILL it in the middle of an upgrade.

    The data directory is taken from ``XDG_DATA_HOME`` and must already hold a
    database that needs upgrading.

    Raises:
        RuntimeError: If the child finishes, dies or hangs without reaching the
            pause (for example because there was nothing to upgrade).
    """
    _run_child_and_kill("--migration-child")


def _run_child_and_kill(flag: str, *arguments: str) -> None:
    """Start this file as a child with ``flag``, wait for ``ready``, then SIGKILL it."""
    child = subprocess.Popen(
        [sys.executable, "-I", __file__, flag, *arguments],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=os.environ.copy(),
    )
    assert child.stdout is not None
    assert child.stderr is not None
    try:
        ready, _, _ = select.select([child.stdout], [], [], READY_TIMEOUT_SECONDS)
        if not ready or child.stdout.readline().strip() != "ready":
            child.kill()
            _, errors = child.communicate()
            raise RuntimeError(f"child never reached its transaction pause: {errors}")
        child.kill()  # SIGKILL: no cleanup, no commit
    finally:
        child.wait()
        child.stdout.close()
        child.stderr.close()


def _pause() -> None:
    """Tell the parent we are inside the transaction, then wait to be killed."""
    print("ready", flush=True)
    time.sleep(120)


def _writer_child(title: str) -> None:
    """Child side of ``kill_writer_mid_transaction``."""
    from tq.storage.configuration import ConfigurationFile
    from tq.storage.environment import Environment
    from tq.storage.paths import database_path
    from tq.storage.task_store import TaskStore

    settings = ConfigurationFile().read()
    store = TaskStore(database_path(Environment.of_this_process(), settings), settings)
    connection = store._connection
    connection.create_function("pause_here", 0, _pause)
    connection.execute(
        "CREATE TEMP TRIGGER pause_after_insert AFTER INSERT ON tasks "
        "BEGIN SELECT pause_here(); END"
    )
    store.add(title, None, datetime.now(UTC))


def _migration_child() -> None:
    """Child side of ``kill_migration_midway``."""
    import sqlite3

    from tq.storage import connection as storage_connection
    from tq.storage.configuration import ConfigurationFile
    from tq.storage.environment import Environment
    from tq.storage.paths import database_path
    from tq.storage.schema import SCHEMA_VERSION
    from tq.storage.task_store import TaskStore

    real_connect = sqlite3.connect

    class PausingConnection:
        """Passes everything through, but pauses when the version bump is attempted."""

        def __init__(self, real: sqlite3.Connection) -> None:
            self._real = real

        def execute(self, sql: str, *args: object) -> sqlite3.Cursor:
            if f"user_version = {SCHEMA_VERSION}" in sql:
                _pause()
            return self._real.execute(sql, *args)

        def __getattr__(self, name: str) -> object:
            return getattr(self._real, name)

    storage_connection.sqlite3.connect = lambda *a, **k: PausingConnection(real_connect(*a, **k))
    settings = ConfigurationFile().read()
    TaskStore(database_path(Environment.of_this_process(), settings), settings).close()


if __name__ == "__main__":
    if "--writer-child" in sys.argv:
        _writer_child(sys.argv[sys.argv.index("--writer-child") + 1])
    elif "--migration-child" in sys.argv:
        _migration_child()
