"""The write lock that steps hold from a second connection, shared by the step modules."""

import sqlite3
from dataclasses import replace

from support.world import World

SHORT_BUSY_TIMEOUT = 0.2  # a command that waits for the lock fails in 0.2 s, not 5 s


def take_write_lock(
    world: World, *, shorten_timeout: bool = True, release_from_timer: bool = False
) -> sqlite3.Connection:
    """Take the write lock from a second connection.

    The busy timeout is shortened unless ``shorten_timeout`` is false. Set
    ``release_from_timer`` when another thread will roll the lock back.
    The caller keeps the connection in its ``surroundings``, whose fixture releases it.
    """
    if shorten_timeout:
        world.settings = replace(world.settings, busy_timeout_seconds=SHORT_BUSY_TIMEOUT)
    lock = sqlite3.connect(
        world.db_path, isolation_level=None, check_same_thread=not release_from_timer
    )
    lock.execute("BEGIN IMMEDIATE")
    return lock
