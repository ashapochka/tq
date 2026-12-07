"""Delivering a notice, and stopping the watchdog after it (D3, D6).

Failures that are only warnings are printed here, as ``notify: <reason>`` on standard error.
"""

import sys
from pathlib import Path

from notify_lib import heartbeat, watchdog
from notify_lib.settings import NotifierError, Settings, load_settings
from notify_lib.telegram import notice_text, send_message
from notify_lib.toast import show_toast

LAST_NOTICE = "last-notice"


def warn(text: str) -> None:
    """Print one ``notify:`` line to standard error."""
    print(f"notify: {text}", file=sys.stderr)


def deliver(
    settings: Settings, state: Path, title: str, brief: str, search_path: str | None
) -> bool:
    """Show the toast and send the Telegram message.

    Returns:
        True when the message was sent; otherwise the reason is printed and it is False.
    """
    if settings.toast:
        try:
            show_toast(title, brief, search_path, settings.timeout_seconds)
        except NotifierError as error:
            warn(f"the desktop notice failed: {error}")
    try:
        send_message(settings, notice_text(title, brief))
    except NotifierError as error:
        warn(f"the notice was not sent: {error}")
        return False
    return True


def record_notice(state: Path) -> None:
    """Record the time of a notice: ``last-notice``'s modification time is now."""
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    (state / LAST_NOTICE).touch()


def stop_and_pause(config: Path, state: Path, none_line: str = "") -> bool:
    """Stop the watchdog, wait for it, then load the settings and pause the check.

    The settings are read only after ``stop_watchdog`` has returned, so a refused settings
    file never keeps the watchdog running, and no ping lands after the pause.

    Args:
        config: The settings file.
        state: The state folder.
        none_line: Said when no watchdog ran (nothing is loaded then); nothing is said
            when it is empty.

    Returns:
        False when the pause failed (a warning was printed), else True.

    Raises:
        NotifierError: If the watchdog does not stop; the check is not paused then.
    """
    pid = watchdog.stop_watchdog(state)
    if pid is None:
        if none_line:
            print(none_line)
        return True
    print(f"watchdog {pid} stopped")
    try:
        heartbeat.pause(load_settings(config))
    except NotifierError as error:
        warn(f"the check was not paused: {error}")
        return False
    print("check paused")
    return True
