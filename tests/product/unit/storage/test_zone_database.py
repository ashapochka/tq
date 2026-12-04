"""Tests of ``ZoneDatabase``: the system's time zone database, read on the real system."""

import os
import zoneinfo
from pathlib import Path

import pytest

from tq.storage import zone_database
from tq.storage.zone_database import ZoneDatabase


def test_the_system_has_zones() -> None:
    assert ZoneDatabase().has_zones() is True


def test_a_system_without_a_zone_database_has_no_zones(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(zoneinfo, "available_timezones", lambda: set())
    assert ZoneDatabase().has_zones() is False


@pytest.mark.parametrize("name", ["Europe/Berlin", "UTC", "Etc/GMT-3", "America/New_York"])
def test_a_zone_the_system_loads_is_known(name: str) -> None:
    assert ZoneDatabase().knows(name) is True


@pytest.mark.parametrize("name", ["Nowhere/Land", "Mars", "Europe/Berlinn", "../escape"])
def test_a_name_the_system_cannot_load_is_not_known(name: str) -> None:
    assert ZoneDatabase().knows(name) is False


def test_an_absolute_path_to_an_existing_file_is_known(tmp_path: Path) -> None:
    zone_file = tmp_path / "my-zone"
    zone_file.write_bytes(b"not read by the check")
    assert ZoneDatabase().knows(str(zone_file)) is True


def test_an_absolute_path_to_a_missing_file_is_not_known(tmp_path: Path) -> None:
    assert ZoneDatabase().knows(str(tmp_path / "no-such-zone")) is False


def test_a_zone_the_system_cannot_read_is_not_known(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(name: str) -> None:
        raise PermissionError(13, "Permission denied", name)

    monkeypatch.setattr(zone_database.zoneinfo, "ZoneInfo", refuse)
    assert ZoneDatabase().knows("Europe/Berlin") is False


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores folder permissions")
def test_a_zone_path_in_a_folder_that_may_not_be_entered_is_not_known(tmp_path: Path) -> None:
    folder = tmp_path / "locked"
    folder.mkdir()
    zone_file = folder / "zone"
    zone_file.write_bytes(b"not read by the check")
    folder.chmod(0)
    try:
        assert ZoneDatabase().knows(str(zone_file)) is False
    finally:
        folder.chmod(0o700)
