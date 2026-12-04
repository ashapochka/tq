"""Tests of ``judge_time_zone`` and ``unknown_time_zone``: does ``TZ`` name something unreadable?

Only a value that is neither a zone the system knows nor a POSIX rule with an offset is
reported. When the system has no zone database at all, nothing can be judged, so nothing is
reported. The cases are those of the former ``cli.time_zone`` tests, moved with the rule.
"""

import zoneinfo
from pathlib import Path

import pytest

from tq.service.time_zone import judge_time_zone, unknown_time_zone
from tq.storage.zone_database import ZoneDatabase


def judge(value: str) -> str | None:
    """Judge ``value`` against the real system's zones."""
    return judge_time_zone(value, ZoneDatabase())


def test_an_empty_tz_is_not_reported() -> None:
    assert judge("") is None


@pytest.mark.parametrize("name", ["Europe/Berlin", "UTC", "Etc/GMT-3", "America/New_York"])
def test_a_zone_the_system_knows_is_not_reported(name: str) -> None:
    assert judge(name) is None


@pytest.mark.parametrize("name", ["Europe/Berlin", "UTC"])
def test_a_leading_colon_is_dropped_before_the_checks(name: str) -> None:
    assert judge(f":{name}") is None


def test_an_absolute_path_to_a_file_that_exists_is_not_reported(tmp_path: Path) -> None:
    zone_file = tmp_path / "my-zone"
    zone_file.write_bytes(b"not read by the check")
    assert judge(str(zone_file)) is None
    assert judge(f":{zone_file}") is None


def test_an_absolute_path_to_a_missing_file_is_reported(tmp_path: Path) -> None:
    missing = str(tmp_path / "no-such-zone")
    assert judge(missing) == missing


@pytest.mark.parametrize("rule", ["EST5EDT", "UTC-3", "<+03>-3", "CET-1", "JST-9", "PST8:30"])
def test_a_posix_rule_with_an_offset_is_not_reported(rule: str) -> None:
    assert judge(rule) is None


@pytest.mark.parametrize("value", ["Nowhere/Land", "Mars", "Europe/Berlinn", "12", "x/y/z"])
def test_a_name_the_system_does_not_know_is_reported_as_typed(value: str) -> None:
    assert judge(value) == value


def test_a_name_with_a_leading_colon_is_reported() -> None:
    result = judge(":Nowhere/Land")
    assert result is not None
    assert "Nowhere/Land" in result


def test_a_system_without_a_zone_database_reports_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(zoneinfo, "available_timezones", lambda: set())
    assert judge("Nowhere/Land") is None


def test_a_system_with_a_zone_database_still_reports_an_unknown_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(zoneinfo, "available_timezones", lambda: {"UTC"})
    assert judge("Nowhere/Land") == "Nowhere/Land"


def test_an_unset_tz_of_this_process_is_not_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TZ")
    assert unknown_time_zone() is None


def test_a_known_tz_of_this_process_is_not_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TZ", "Europe/Berlin")
    assert unknown_time_zone() is None


def test_an_unknown_tz_of_this_process_is_reported_as_typed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TZ", "Nowhere/Land")
    assert unknown_time_zone() == "Nowhere/Land"
