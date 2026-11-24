"""Unit tests run in a fixed time zone so that local-time rules are repeatable."""

import time
from collections.abc import Iterator

import pytest


@pytest.fixture(autouse=True)
def utc_time_zone(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Set the process time zone to UTC for the test, then restore it."""
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()
