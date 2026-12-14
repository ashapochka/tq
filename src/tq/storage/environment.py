"""Persistence layer: the environment variables tq uses."""

import os
from collections.abc import Mapping
from pathlib import Path


class Environment:
    """The environment variables tq uses, read from a mapping (normally ``os.environ``)."""

    def __init__(self, variables: Mapping[str, str]) -> None:
        """Keep the mapping to read from.

        Args:
            variables: The environment variables by name.
        """
        self._variables = variables

    @classmethod
    def of_this_process(cls) -> "Environment":
        """Make the environment of the running process.

        Returns:
            An ``Environment`` reading ``os.environ``.
        """
        return cls(os.environ)

    def time_zone(self) -> str:
        """Return the value of ``TZ`` as set, or ``""`` when it is not set."""
        return self._variables.get("TZ", "")

    def search_path(self) -> str:
        """Return the value of ``PATH`` as set, or ``""`` when it is not set."""
        return self._variables.get("PATH", "")

    def data_home(self) -> Path:
        """Return the XDG data home.

        Returns:
            ``XDG_DATA_HOME`` when it is an absolute path, else ``.local/share`` in the
            home folder (``HOME`` from the mapping when set and not empty, else the system's).
        """
        return self._xdg_home("XDG_DATA_HOME", "share")

    def state_home(self) -> Path:
        """Return the XDG state home.

        Returns:
            ``XDG_STATE_HOME`` when it is an absolute path, else ``.local/state`` in the
            home folder (as for ``data_home``).
        """
        return self._xdg_home("XDG_STATE_HOME", "state")

    def variable(self, name: str) -> str:
        """Return the value of the variable ``name`` as set, or ``""`` when it is not set."""
        return self._variables.get(name, "")

    def _xdg_home(self, variable: str, fallback: str) -> Path:
        """Return ``variable`` when it is an absolute path, else ``.local/<fallback>``."""
        configured = self._variables.get(variable, "")
        if configured and Path(configured).is_absolute():
            return Path(configured)
        home = self._variables.get("HOME", "")
        return (Path(home) if home else Path.home()) / ".local" / fallback
