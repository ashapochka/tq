"""What each ``notify.py`` subcommand does (D3), apart from reading the command line.

Every function raises ``NotifierError`` for a failure that ends the command with status 1;
the caller prints it. A warning (a failed toast, a failed pause) is printed by ``notice``.
"""

import json
import os
import signal
import sys
import time
from contextlib import suppress
from pathlib import Path, PurePath
from types import FrameType
from typing import TextIO

from notify_lib import heartbeat, watchdog
from notify_lib.notice import LAST_NOTICE, deliver, record_notice, stop_and_pause, warn
from notify_lib.settings import NotifierError, load_settings, write_template

_RECENT_SECONDS = 15 * 60
_HOOK_BODY = "Open the session to answer."
# The hook's titles by notification type; "" is a hook input without a type.
_HOOK_TITLES = {
    "permission_prompt": "needs a permission",
    "idle_prompt": "waits for you",
    "elicitation_dialog": "asks a question",
    "": "needs you",
}


def _read_brief(text: str | None, file: str | None) -> str:
    """Return the brief given by ``--text``, or read it from ``--file``."""
    if text is not None:
        return text
    path = Path(file or "")
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as error:
        raise NotifierError(f"cannot read {path}: {error.strerror}") from None


def send(
    config: Path,
    state: Path,
    title: str,
    text: str | None,
    file: str | None,
    search_path: str | None,
) -> int:
    """``send``: a notice, then the watchdog is stopped and the check paused.

    A failed pause, or a watchdog that does not stop, is a warning; it does not change the status.
    """
    settings = load_settings(config)
    brief = _read_brief(text, file)
    if not deliver(settings, state, title, brief, search_path):
        return 1
    record_notice(state)
    print("notice sent")
    try:
        stop_and_pause(config, state)
    except NotifierError as error:
        warn(str(error))
    return 0


def _idle_prompt_is_covered(state: Path) -> bool:
    """Whether an idle prompt needs no notice: a watchdog runs, or a notice is recent."""
    running = watchdog.read_pid(state)
    if running is not None and watchdog.is_watchdog(running):
        return True
    last = state / LAST_NOTICE
    return last.exists() and time.time() - last.stat().st_mtime < _RECENT_SECONDS


def hook(config: Path, state: Path, stdin: TextIO, search_path: str | None) -> int:
    """``hook``: a notice for a ``Notification`` hook's input, never with its message text."""
    try:
        config.stat()
    except FileNotFoundError:
        return 0
    except OSError:
        pass  # load_settings below words the reason
    data: object = None
    with suppress(ValueError):
        data = json.loads(stdin.read())
    if not isinstance(data, dict):
        raise NotifierError("the hook's input is not a JSON object")
    kind = str(data.get("notification_type") or "")
    if kind not in _HOOK_TITLES or (kind == "idle_prompt" and _idle_prompt_is_covered(state)):
        return 0
    project = PurePath(str(data.get("cwd") or "")).name or "claude"
    settings = load_settings(config)
    title = f"{project}: {_HOOK_TITLES[kind]}"
    if not deliver(settings, state, title, _HOOK_BODY, search_path):
        return 1
    if kind == "idle_prompt":
        record_notice(state)
    return 0


def _end_watch(signum: int, frame: FrameType | None) -> None:
    """End the watchdog on ``SIGTERM``, even in the middle of a sleep."""
    raise SystemExit(0)


def _say(line: str) -> None:
    """Print a line at once: a ``notify: `` warning to standard error, the rest to standard out."""
    print(line, file=sys.stderr if line.startswith("notify: ") else sys.stdout, flush=True)


def watch(config: Path, state: Path) -> int:
    """``watch``: ping the check in the foreground until the session ends or ``SIGTERM``."""
    settings = load_settings(config)
    if settings.ping_url is None:
        raise NotifierError(f"the heartbeat is not set up: {config} lacks healthchecks.ping_url")
    session = watchdog.find_session(os.getpid())
    if session is None:
        raise NotifierError("no Claude Code session above this process")
    running = watchdog.read_pid(state)
    if running is not None and watchdog.is_watchdog(running):
        print(f"a watchdog already runs (pid {running})")
        return 0
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    (state / LAST_NOTICE).unlink(missing_ok=True)  # a go-ahead ends the wait
    (state / watchdog.PID_FILE).write_text(f"{os.getpid()}\n", encoding="utf-8")
    (state / watchdog.ACTIVITY_FILE).touch()
    print(f"watching session {session}; pinging every {settings.period_seconds:g} s", flush=True)
    previous = signal.signal(signal.SIGTERM, _end_watch)
    try:
        watchdog.watch_loop(
            settings,
            state,
            session,
            alive=watchdog.pid_alive,
            ping=lambda: heartbeat.ping(settings),
            now=time.time,
            sleep=time.sleep,
            say=_say,
        )
    finally:
        signal.signal(signal.SIGTERM, previous)
        (state / watchdog.PID_FILE).unlink(missing_ok=True)
    return 0


def stop(config: Path, state: Path) -> int:
    """``stop``: stop the watchdog and pause the check."""
    return 0 if stop_and_pause(config, state, none_line="no watchdog runs") else 1


def init(config: Path) -> int:
    """``init``: write the settings template."""
    write_template(config)
    print(f"wrote {config}; fill in its values")
    return 0
