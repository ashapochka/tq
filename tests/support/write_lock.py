"""The write lock that steps hold from a second connection, shared by the step modules."""

import sqlite3
from dataclasses import replace

from support.world import World

SHORT_BUSY_TIMEOUT = 0.2  # a command that waits for the lock fails in 0.2 s, not 5 s


def take_write_lock(world: World) -> sqlite3.Connection:
    """Take the write lock from a second connection and shorten the busy timeout.

    The caller keeps the connection in its ``surroundings``, whose fixture releases it.
    """
    world.settings = replace(world.settings, busy_timeout_seconds=SHORT_BUSY_TIMEOUT)
    lock = sqlite3.connect(world.db_path, isolation_level=None)
    lock.execute("BEGIN IMMEDIATE")
    return lock
