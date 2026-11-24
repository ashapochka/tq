"""Test helper: crash a writer after its INSERT but before its COMMIT.

``kill_writer_mid_transaction`` starts a child process that opens the real
store, arranges to pause *inside* the ``add`` transaction (a temporary trigger
on the child's own connection calls a Python function that signals and sleeps),
and is then killed with SIGKILL. The result is exactly the situation the
storage layer must survive: a process dying between BEGIN and COMMIT.

This is white-box on purpose: it uses ``TaskStore._connection``.
"""

import os
import select
import subprocess
import sys
import time
from datetime import datetime, timezone

READY_TIMEOUT_SECONDS = 30


def kill_writer_mid_transaction() -> None:
    """Run a writer in a child process and SIGKILL it inside its transaction.

    The data directory is taken from ``XDG_DATA_HOME`` in the environment.

    Raises:
        RuntimeError: If the child dies or hangs before reaching the pause.
    """
    child = subprocess.Popen(
        [sys.executable, "-I", __file__, "--child"],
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
            raise RuntimeError(f"writer never reached its transaction pause: {errors}")
        child.kill()  # SIGKILL: no cleanup, no commit
    finally:
        child.wait()
        child.stdout.close()
        child.stderr.close()


def _child() -> None:
    """Child side: add a task and pause inside the transaction."""
    from tq.storage.paths import database_path
    from tq.storage.task_store import TaskStore

    store = TaskStore(database_path())

    def pause_here() -> None:
        print("ready", flush=True)
        time.sleep(120)

    connection = store._connection
    connection.create_function("pause_here", 0, pause_here)
    connection.execute(
        "CREATE TEMP TRIGGER pause_after_insert AFTER INSERT ON tasks "
        "BEGIN SELECT pause_here(); END"
    )
    store.add("interrupted task", None, datetime.now(timezone.utc))


if __name__ == "__main__":
    if "--child" in sys.argv:
        _child()
