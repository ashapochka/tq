"""Persistence layer: tq's configuration file, ``config.toml`` next to the package.

The file holds the version, the names and the tuning values. It is read and checked at every
start; the first problem found is reported (order: file, TOML, missing keys, then values).
"""

import math
import tomllib
from collections.abc import Callable
from datetime import time
from pathlib import Path
from typing import Any

from tq.domain.errors import TqError
from tq.domain.settings import Settings

CONFIGURATION_FILE = Path(__file__).resolve().parent.parent / "config.toml"
"""The configuration file that ships with the package."""


def _is_text(value: object) -> bool:
    return isinstance(value, str) and value != ""


def _is_positive_number(value: object) -> bool:
    if not isinstance(value, int | float) or isinstance(value, bool):
        return False
    try:
        seconds = float(value)
    except OverflowError:  # an integer too large for a float is not a usable timeout
        return False
    return math.isfinite(seconds) and seconds > 0


def _is_time_of_day(value: object) -> bool:
    return isinstance(value, time)


def _is_positive_whole_number(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


_TEXT = "must be text that is not empty"

# Every value of the file in the order of the design: table, key, validity check, requirement.
_RULES: list[tuple[str, str, Callable[[object], bool], str]] = [
    ("project", "version", _is_text, _TEXT),
    ("names", "command", _is_text, _TEXT),
    ("names", "data_directory", _is_text, _TEXT),
    ("names", "database_file", _is_text, _TEXT),
    ("names", "trace_variable", _is_text, _TEXT),
    ("names", "trace_file", _is_text, _TEXT),
    ("names", "calendar_credentials_file", _is_text, _TEXT),
    ("tuning", "busy_timeout_seconds", _is_positive_number, "must be a number above 0"),
    (
        "tuning",
        "default_due_time",
        _is_time_of_day,
        "must be a time of day, such as 09:00:00",
    ),
    (
        "tuning",
        "max_ids_per_command",
        _is_positive_whole_number,
        "must be a whole number of 1 or more",
    ),
    ("tuning", "watch_interval_seconds", _is_positive_number, "must be a number above 0"),
    ("tuning", "reminder_busy_timeout_seconds", _is_positive_number, "must be a number above 0"),
    ("tuning", "toast_timeout_seconds", _is_positive_number, "must be a number above 0"),
    ("tuning", "trace_frames", _is_positive_whole_number, "must be a whole number of 1 or more"),
    (
        "tuning",
        "calendar_timeout_seconds",
        _is_positive_whole_number,
        "must be a whole number of 1 or more",
    ),
    (
        "tuning",
        "calendar_sign_in_seconds",
        _is_positive_whole_number,
        "must be a whole number of 1 or more",
    ),
    (
        "tuning",
        "calendar_max_read_bytes",
        _is_positive_whole_number,
        "must be a whole number of 1 or more",
    ),
]


class ConfigurationError(TqError):
    """The configuration file is missing, unreadable, not TOML, or lacks a valid value."""

    def __init__(self, file: Path, problem: str) -> None:
        """Build the message from the file and the problem.

        Args:
            file: The configuration file.
            problem: What is wrong with it, as one phrase.
        """
        super().__init__(f"cannot use the configuration file {file}: {problem}")


class ConfigurationFile:
    """tq's configuration file."""

    def __init__(self, path: Path | None = None) -> None:
        """Remember the path of the file.

        Args:
            path: The file to read; defaults to ``CONFIGURATION_FILE``, looked up when called.
        """
        self._path = CONFIGURATION_FILE if path is None else path

    @property
    def path(self) -> Path:
        """The file this object reads."""
        return self._path

    def read(self) -> Settings:
        """Read and check every value.

        Returns:
            The settings the file holds.

        Raises:
            ConfigurationError: If the file does not exist, cannot be read, is not valid
                TOML, or a value is missing or invalid.
        """
        data = self._parse()
        for table, key, _, _ in _RULES:
            values = data.get(table)
            if not isinstance(values, dict) or key not in values:
                raise ConfigurationError(self._path, f"{table}.{key} is missing")
        for table, key, is_valid, requirement in _RULES:
            if not is_valid(data[table][key]):
                raise ConfigurationError(self._path, f"{table}.{key} {requirement}")
        return Settings(
            version=data["project"]["version"],
            command=data["names"]["command"],
            data_directory=data["names"]["data_directory"],
            database_file=data["names"]["database_file"],
            busy_timeout_seconds=float(data["tuning"]["busy_timeout_seconds"]),
            default_due_time=data["tuning"]["default_due_time"],
            max_ids_per_command=data["tuning"]["max_ids_per_command"],
            watch_interval_seconds=float(data["tuning"]["watch_interval_seconds"]),
            reminder_busy_timeout_seconds=float(data["tuning"]["reminder_busy_timeout_seconds"]),
            toast_timeout_seconds=float(data["tuning"]["toast_timeout_seconds"]),
            trace_variable=data["names"]["trace_variable"],
            trace_file=data["names"]["trace_file"],
            trace_frames=data["tuning"]["trace_frames"],
            calendar_credentials_file=data["names"]["calendar_credentials_file"],
            calendar_timeout_seconds=data["tuning"]["calendar_timeout_seconds"],
            calendar_sign_in_seconds=data["tuning"]["calendar_sign_in_seconds"],
            calendar_max_read_bytes=data["tuning"]["calendar_max_read_bytes"],
        )

    def _parse(self) -> dict[str, Any]:
        """Read the file and parse it as TOML, turning every failure into the error."""
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError as error:
            raise ConfigurationError(self._path, "it does not exist") from error
        except OSError as error:
            reason = error.strerror or str(error)
            problem = f"it cannot be read, {reason[:1].lower()}{reason[1:]}"
            raise ConfigurationError(self._path, problem) from error
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as error:
            problem = "it is not valid TOML, its bytes are not UTF-8 text"
            raise ConfigurationError(self._path, problem) from error
        try:
            return tomllib.loads(text)
        except ValueError as error:
            # TOMLDecodeError is a ValueError; tomllib also lets int()'s 4300-digit limit
            # through as a plain ValueError, which must still be one line, not a traceback.
            message = str(error)
            problem = f"it is not valid TOML, {message[:1].lower()}{message[1:]}"
            raise ConfigurationError(self._path, problem) from error
