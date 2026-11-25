"""Converting moments to the whole seconds since 1970 UTC that the database stores."""

from datetime import datetime, timezone


def to_epoch(moment: datetime, name: str) -> int:
    """Convert a timezone-aware datetime to whole seconds since 1970 UTC.

    Args:
        moment: The moment. Must be timezone-aware.
        name: What the moment is, used in the error message.

    Returns:
        The seconds, rounded down.

    Raises:
        ValueError: If ``moment`` has no time zone.
    """
    if moment.tzinfo is None:
        raise ValueError(f"{name} must be timezone-aware")
    return int(moment.timestamp())


def from_epoch(seconds: int) -> datetime:
    """Convert whole seconds since 1970 UTC to a timezone-aware UTC datetime."""
    return datetime.fromtimestamp(seconds, tz=timezone.utc)
