"""The notifier's settings file: where it lives, the checks it must pass, its template (D1).

The file holds secrets, so no message in this module ever contains a value from it.
"""

import math
import os
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_FOLDER = "agent-team"

_TEMPLATE = """\
# The team notifier's settings and secrets (ADR-27). Keep this file mode 0600.
# Never paste its values into a chat, a commit or a log.

[telegram]
bot_token = ""
chat_id = ""

[healthchecks]
ping_url = ""
api_key = ""

[desktop]
toast = true
"""


class NotifierError(Exception):
    """The notifier could not do its job. The message is the reason, never a secret."""


@dataclass(frozen=True)
class Settings:
    """The values of the settings file, with the defaults of the optional ones."""

    path: Path
    bot_token: str
    chat_id: str
    telegram_api: str
    ping_url: str | None
    api_key: str | None
    checks_api: str
    toast: bool
    timeout_seconds: float
    period_seconds: float
    idle_minutes: float


def _xdg_folder(environ: Mapping[str, str], name: str, default: Path) -> Path:
    """Return the variable's folder when it is an absolute path, else the default."""
    value = Path(environ.get(name, ""))
    return value if value.is_absolute() else default


def config_path(environ: Mapping[str, str], home: Path) -> Path:
    """Return the settings file's path.

    Args:
        environ: The environment variables.
        home: The user's home folder.

    Returns:
        ``<config>/agent-team/notifier.toml``.
    """
    config = _xdg_folder(environ, "XDG_CONFIG_HOME", home / ".config")
    return config / _FOLDER / "notifier.toml"


def state_folder(environ: Mapping[str, str], home: Path) -> Path:
    """Return the folder of the notifier's state files.

    Args:
        environ: The environment variables.
        home: The user's home folder.

    Returns:
        ``<state>/agent-team``.
    """
    return _xdg_folder(environ, "XDG_STATE_HOME", home / ".local" / "state") / _FOLDER


def _check_file(path: Path) -> None:
    """Refuse a file that is missing, owned by another user or open to others."""
    try:
        info = path.stat()
    except FileNotFoundError:
        reason = f"the notifier is not set up: {path} does not exist (run: notify.py init)"
        raise NotifierError(reason) from None
    except OSError as error:
        raise NotifierError(f"{path} cannot be read: {error.strerror}") from None
    if info.st_uid != os.getuid():
        raise NotifierError(f"{path} is refused: it belongs to another user")
    if info.st_mode & 0o077:
        reason = f"{path} is refused: group or others have access to it (run: chmod 600 {path})"
        raise NotifierError(reason)


def _text(table: Mapping[str, Any], key: str) -> str:
    """Return a text value of the table, or an empty text when it is absent."""
    return str(table.get(key) or "")


def _table(data: Mapping[str, Any], name: str) -> Mapping[str, Any]:
    """Return a table of the parsed file, or an empty one when it is absent."""
    table = data.get(name)
    return table if isinstance(table, dict) else {}


def _number(path: Path, table: Mapping[str, Any], key: str, default: float, label: str) -> float:
    """Return a finite number above zero; refuse a TOML string, boolean, table or array."""
    value = table.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise NotifierError(f"{path} holds a non-number in {label}")
    if not math.isfinite(value) or value <= 0:
        raise NotifierError(f"{path} needs a number above zero in {label}")
    return float(value)


def load_settings(path: Path) -> Settings:
    """Check the settings file and read it.

    Args:
        path: The settings file.

    Returns:
        The settings, with defaults for the optional keys.

    Raises:
        NotifierError: If the file is missing, owned by another user, open to group or
            others, unreadable, not TOML, holds a non-number in a numeric key, or lacks
            ``telegram.bot_token`` or ``telegram.chat_id``.
    """
    _check_file(path)
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise NotifierError(f"{path} cannot be read: {error.strerror}") from None
    except ValueError as error:
        raise NotifierError(f"{path} cannot be read: {error}") from None
    watch = _table(data, "watch")
    timeout = _number(path, data, "timeout_seconds", 10, "timeout_seconds")
    period = _number(path, watch, "period_seconds", 300, "watch.period_seconds")
    idle = _number(path, watch, "idle_minutes", 30, "watch.idle_minutes")
    telegram = _table(data, "telegram")
    for key in ("bot_token", "chat_id"):
        if not _text(telegram, key):
            raise NotifierError(f"{path} lacks telegram.{key}")
    healthchecks = _table(data, "healthchecks")
    return Settings(
        path=path,
        bot_token=_text(telegram, "bot_token"),
        chat_id=_text(telegram, "chat_id"),
        telegram_api=_text(telegram, "api_base") or "https://api.telegram.org",
        ping_url=_text(healthchecks, "ping_url") or None,
        api_key=_text(healthchecks, "api_key") or None,
        checks_api=_text(healthchecks, "api_base") or "https://healthchecks.io",
        toast=bool(_table(data, "desktop").get("toast", True)),
        timeout_seconds=timeout,
        period_seconds=period,
        idle_minutes=idle,
    )


def write_template(path: Path) -> None:
    """Write the template settings file, readable by its owner only.

    Args:
        path: Where to write it. Its folder is created with mode 0700.

    Raises:
        NotifierError: If the file already exists; it is never overwritten.
    """
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise NotifierError(f"{path} already exists") from None
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(_TEMPLATE)
