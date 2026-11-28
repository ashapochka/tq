"""Run one scenario command as a process, with its lock, kept log and signal."""

from __future__ import annotations

import os
import shlex
import signal
import sqlite3
import subprocess
import threading
import time
from collections.abc import Iterator
from contextlib import AbstractContextManager, ExitStack, contextmanager
from pathlib import Path

from qa_lib.expand import expand_ranges
from qa_lib.locations import SandboxError, database_path
from qa_lib.model import Command


def exit_status(returncode: int) -> int:
    """A process's exit status as a shell shows it: 128 plus the signal's number if killed."""
    return returncode if returncode >= 0 else 128 - returncode


@contextmanager
def held_write_lock(db: Path, seconds: float) -> Iterator[None]:
    """Hold a write lock on ``db`` for ``seconds``, released on time even while the block runs.

    A holder thread takes the lock, sleeps and closes its connection. Entering returns
    once the lock is taken; leaving waits for the release.

    Raises:
        SandboxError: If ``db`` does not exist (checked first), or SQLite refuses the lock.
    """
    if not db.exists():
        raise SandboxError(f"{db} does not exist")
    taken = threading.Event()
    failures: list[sqlite3.Error] = []

    def hold() -> None:
        try:
            connection = sqlite3.connect(db, isolation_level=None)
            try:
                connection.execute("BEGIN IMMEDIATE")
                taken.set()
                time.sleep(seconds)
            finally:
                connection.close()  # closing rolls the open transaction back
        except sqlite3.Error as error:
            failures.append(error)
        finally:
            taken.set()  # also when the lock was never taken, so entering stops waiting

    holder = threading.Thread(target=hold)
    holder.start()
    taken.wait()
    if failures:
        holder.join()
        raise SandboxError(f"cannot hold a write lock on {db}: {failures[0]}")
    try:
        yield
    finally:
        holder.join()


@contextmanager
def kept_write_ahead_log(db: Path) -> Iterator[None]:
    """Leave the writes made inside the block in ``db``'s write-ahead log.

    An open reader keeps the block's writer from being the last connection. Closing it may
    still fold the log into the file, so the files' bytes are saved and written back.

    Raises:
        SandboxError: If ``db`` does not exist, is not in write-ahead-log mode, or SQLite
            refuses it.
    """
    if not db.exists():
        raise SandboxError(f"{db} does not exist")
    connection = _open_reader(db)
    try:
        yield
    finally:
        names = (db, Path(f"{db}-wal"), Path(f"{db}-shm"))
        saved = {path: path.read_bytes() for path in names if path.exists()}
        connection.close()
        for path, content in saved.items():
            path.write_bytes(content)


def _open_reader(db: Path) -> sqlite3.Connection:
    """Open ``db`` and start a read transaction; refuse a file not in write-ahead-log mode."""
    refused = f"cannot keep the write-ahead log of {db}"
    try:
        connection = sqlite3.connect(db, isolation_level=None)
    except sqlite3.Error as error:
        raise SandboxError(f"{refused}: {error}") from error
    try:
        if connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal":
            connection.execute("BEGIN")
            connection.execute("SELECT count(*) FROM sqlite_master").fetchall()
            return connection
        problem = f"{db} is not in write-ahead-log mode"
    except sqlite3.Error as error:
        problem = f"{refused}: {error}"
    connection.close()
    raise SandboxError(problem)


def _hold(
    stack: ExitStack,
    manager: AbstractContextManager[None],
    command: Command,
    name: str,
    db: Path,
) -> None:
    """Enter ``manager`` on ``stack``; say which directive and line went wrong."""
    where = f"line {command.line}: {name}"
    if not db.exists():
        raise SandboxError(
            f"{where} needs a task database, and there is none yet; "
            "start with @db or a command that creates one"
        )
    try:
        stack.enter_context(manager)
    except SandboxError as error:
        raise SandboxError(f"{where}: {error}") from None


def run_command(
    command: Command, tq: Path, env: dict[str, str], cwd: Path, data: Path, timeout: float
) -> tuple[int, list[str], list[str]]:
    """Run one scenario command without a shell, applying its directives.

    The lock (or kept log) is set up first. @signal is sent ``signal_after`` seconds in.

    Returns:
        The exit status and the lines printed to standard output and standard error.

    Raises:
        subprocess.TimeoutExpired: If it does not finish in ``timeout`` seconds.
        SandboxError: If @lock or @keep-wal finds no usable task database.
    """
    words = [str(tq), *shlex.split(expand_ranges(command.text))[1:]]
    db = database_path(data)
    with ExitStack() as stack:
        if command.lock_seconds is not None:
            _hold(stack, held_write_lock(db, command.lock_seconds), command, "@lock", db)
        if command.keep_wal:
            _hold(stack, kept_write_ahead_log(db), command, "@keep-wal", db)
        return _spawn(words, command, env, cwd, timeout)


def _closed_output() -> int:
    """The write end of a pipe with no reader."""
    reader, writer = os.pipe()
    os.close(reader)
    return writer


def _spawn(
    words: list[str], command: Command, env: dict[str, str], cwd: Path, timeout: float
) -> tuple[int, list[str], list[str]]:
    """Start the process, send its signal on time and collect what it printed."""
    closed = _closed_output() if command.stdout_closed else None
    try:
        with subprocess.Popen(
            words,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE if closed is None else closed,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
            cwd=cwd,
        ) as process:
            timer = _signal_timer(process, command)
            try:
                out, err = process.communicate(command.stdin or "", timeout=timeout)
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()
                raise
            finally:
                if timer is not None:
                    timer.cancel()
    finally:
        if closed is not None:
            os.close(closed)
    return exit_status(process.returncode), (out or "").splitlines(), err.splitlines()


def _signal_timer(process: subprocess.Popen[str], command: Command) -> threading.Timer | None:
    """A started timer that sends the command's signal, or None when it has none."""
    if command.signal is None:
        return None
    number = getattr(signal, f"SIG{command.signal}")
    timer = threading.Timer(command.signal_after, process.send_signal, [number])
    timer.start()
    return timer
