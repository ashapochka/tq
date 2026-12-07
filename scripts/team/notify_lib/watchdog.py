"""The watchdog: finding the session, the ping loop and stopping it (D5, D6).

This module never pauses the check: ``stop_watchdog`` returns once the watchdog has
exited, and only then do the callers pause (ADR-29, rule 4).
"""

import os
import signal
import time
from collections.abc import Callable
from pathlib import Path

from notify_lib.settings import NotifierError, Settings

PID_FILE = "watchdog.pid"
ACTIVITY_FILE = "activity"
_STOP_WAIT_SECONDS = 15
_STOP_POLL_SECONDS = 0.1


def _parent_of(pid: int, proc: Path) -> int | None:
    """Return the parent of a process from ``<proc>/<pid>/stat``, or None if unreadable.

    The command name sits in parentheses and may hold spaces, so the fields are counted
    after the last closing parenthesis: the state comes first, then the parent.
    """
    try:
        stat = (proc / str(pid) / "stat").read_text(encoding="utf-8")
    except OSError:
        return None
    fields = stat.rpartition(")")[2].split()
    return int(fields[1]) if len(fields) > 1 and fields[1].isdigit() else None


def _name_of(pid: int, proc: Path) -> str:
    """Return a process's command name from ``<proc>/<pid>/comm``, or "" if unreadable."""
    try:
        return (proc / str(pid) / "comm").read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def find_session(pid: int, proc: Path = Path("/proc")) -> int | None:
    """Return the nearest ancestor of ``pid`` (not ``pid`` itself) named ``claude``.

    Args:
        pid: The process to start from.
        proc: The folder that holds the process table.

    Returns:
        The ancestor's pid, or None when the walk ends without finding one.
    """
    parent = _parent_of(pid, proc)
    while parent is not None and parent > 0:
        if _name_of(parent, proc) == "claude":
            return parent
        parent = _parent_of(parent, proc)
    return None


def pid_alive(pid: int) -> bool:
    """Whether a process with this pid exists."""
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def is_watchdog(pid: int, proc: Path = Path("/proc")) -> bool:
    """Whether the process is a ``notify.py watch``, from ``<proc>/<pid>/cmdline``.

    Args:
        pid: The process to check.
        proc: The folder that holds the process table.

    Returns:
        True when an argument ends in ``notify.py`` and another is ``watch``; False when
        the command line is unreadable.
    """
    try:
        raw = (proc / str(pid) / "cmdline").read_bytes()
    except OSError:
        return False
    arguments = raw.decode("utf-8", errors="replace").split("\0")
    return "watch" in arguments and any(a.endswith("notify.py") for a in arguments)


def read_pid(state: Path) -> int | None:
    """Return the pid in the state folder's ``watchdog.pid``, or None if there is none."""
    path = state / PID_FILE
    text = path.read_text(encoding="utf-8").strip() if path.exists() else ""
    return int(text) if text.isdigit() else None


def watch_loop(
    settings: Settings,
    state: Path,
    session: int,
    *,
    alive: Callable[[int], bool],
    ping: Callable[[], None],
    now: Callable[[], float],
    sleep: Callable[[float], None],
    say: Callable[[str], None],
) -> None:
    """Ping the check each period while the session lives and has been active.

    Args:
        settings: The period and the idle limit come from here.
        state: The state folder; its ``activity`` file's modification time is the last tool call.
        session: The session's pid.
        alive: Tells whether a pid is a live process.
        ping: Pings the check; may raise ``NotifierError``.
        now: The time, in seconds since the epoch.
        sleep: Waits for some seconds.
        say: Prints one line.

    The function returns when the session is gone, after removing ``watchdog.pid``.
    """
    idle = False
    limit = settings.idle_minutes * 60
    while alive(session):
        if now() - (state / ACTIVITY_FILE).stat().st_mtime > limit:
            if not idle:
                say(f"no activity for {settings.idle_minutes:g} min; not pinging")
            idle = True
        else:
            if idle:
                say("activity again; pinging")
            idle = False
            try:
                ping()
            except NotifierError as error:
                say(f"notify: the ping failed: {error}")
        sleep(settings.period_seconds)
    say("the session ended; watchdog stopped")
    (state / PID_FILE).unlink(missing_ok=True)


def stop_watchdog(state: Path) -> int | None:
    """Stop the running watchdog and wait until it has exited.

    Args:
        state: The state folder.

    Returns:
        The stopped watchdog's pid, or None when none ran (a stale pid file is removed).

    Raises:
        NotifierError: If the watchdog is still alive after 15 seconds.
    """
    pid = read_pid(state)
    if pid is None or not is_watchdog(pid):
        (state / PID_FILE).unlink(missing_ok=True)
        return None
    os.kill(pid, signal.SIGTERM)
    deadline = time.monotonic() + _STOP_WAIT_SECONDS
    while pid_alive(pid):
        if time.monotonic() >= deadline:
            raise NotifierError(f"watchdog {pid} did not stop within {_STOP_WAIT_SECONDS} seconds")
        time.sleep(_STOP_POLL_SECONDS)
    (state / PID_FILE).unlink(missing_ok=True)
    return pid
