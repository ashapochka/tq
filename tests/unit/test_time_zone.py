"""Tests of ``unknown_time_zone``: does ``TZ`` name something the system cannot read?

Only a value that is neither a zone the system knows nor a POSIX rule with an offset is
reported. When the system has no zone database at all, nothing can be judged, so nothing is
reported.
"""

import zoneinfo
from pathlib import Path

import pytest

from tq.cli.time_zone import unknown_time_zone


def test_an_unset_tz_is_not_reported() -> None:
    assert unknown_time_zone({}) is None


def test_an_empty_tz_is_not_reported() -> None:
    assert unknown_time_zone({"TZ": ""}) is None


@pytest.mark.parametrize("name", ["Europe/Berlin", "UTC", "Etc/GMT-3", "America/New_York"])
def test_a_zone_the_system_knows_is_not_reported(name: str) -> None:
    assert unknown_time_zone({"TZ": name}) is None


@pytest.mark.parametrize("name", ["Europe/Berlin", "UTC"])
def test_a_leading_colon_is_dropped_before_the_checks(name: str) -> None:
    assert unknown_time_zone({"TZ": f":{name}"}) is None


def test_an_absolute_path_to_a_file_that_exists_is_not_reported(tmp_path: Path) -> None:
    zone_file = tmp_path / "my-zone"
    zone_file.write_bytes(b"not read by the check")
    assert unknown_time_zone({"TZ": str(zone_file)}) is None
    assert unknown_time_zone({"TZ": f":{zone_file}"}) is None


def test_an_absolute_path_to_a_missing_file_is_reported(tmp_path: Path) -> None:
    missing = str(tmp_path / "no-such-zone")
    assert unknown_time_zone({"TZ": missing}) == missing


@pytest.mark.parametrize("rule", ["EST5EDT", "UTC-3", "<+03>-3", "CET-1", "JST-9", "PST8:30"])
def test_a_posix_rule_with_an_offset_is_not_reported(rule: str) -> None:
    assert unknown_time_zone({"TZ": rule}) is None


@pytest.mark.parametrize("value", ["Nowhere/Land", "Mars", "Europe/Berlinn", "12", "x/y/z"])
def test_a_name_the_system_does_not_know_is_reported_as_typed(value: str) -> None:
    assert unknown_time_zone({"TZ": value}) == value


def test_a_name_with_a_leading_colon_is_reported() -> None:
    result = unknown_time_zone({"TZ": ":Nowhere/Land"})
    assert result is not None
    assert "Nowhere/Land" in result


def test_a_system_without_a_zone_database_reports_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(zoneinfo, "available_timezones", lambda: set())
    assert unknown_time_zone({"TZ": "Nowhere/Land"}) is None


def test_a_system_with_a_zone_database_still_reports_an_unknown_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(zoneinfo, "available_timezones", lambda: {"UTC"})
    assert unknown_time_zone({"TZ": "Nowhere/Land"}) == "Nowhere/Land"
