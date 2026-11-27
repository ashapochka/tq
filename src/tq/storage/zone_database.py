"""Persistence layer: the system's time zone database."""

import zoneinfo
from pathlib import Path


class ZoneDatabase:
    """The system's time zone database."""

    def has_zones(self) -> bool:
        """Say whether the system has any zones to judge a name by."""
        return bool(zoneinfo.available_timezones())

    def knows(self, name: str) -> bool:
        """Say whether ``name`` can be used as a zone.

        Args:
            name: A zone name, or an absolute path to a zone file.

        Returns:
            ``True`` when ``name`` is an existing zone file path (starting with ``/``) or a
            zone the system loads.
        """
        try:
            if name.startswith("/") and Path(name).exists():
                return True
        except OSError:  # such as a folder the user may not enter: not a usable zone file
            return False
        try:
            zoneinfo.ZoneInfo(name)
        except (zoneinfo.ZoneInfoNotFoundError, ValueError, OSError):
            return False
        return True
