"""Tests of ``Environment``: the environment variables tq uses, read from a mapping."""

from pathlib import Path

import pytest

from tq.storage.environment import Environment


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home directory for the test, so ``~/.local/share`` is not the real one."""
    directory = tmp_path / "home"
    monkeypatch.setenv("HOME", str(directory))
    return directory


def test_the_time_zone_is_the_value_of_tz_as_set() -> None:
    assert Environment({"TZ": ":Europe/Berlin"}).time_zone() == ":Europe/Berlin"


def test_the_time_zone_is_empty_when_tz_is_not_set() -> None:
    assert Environment({}).time_zone() == ""


def test_the_search_path_is_the_value_of_path_as_set() -> None:
    assert Environment({"PATH": "/a:/b"}).search_path() == "/a:/b"


def test_the_search_path_is_empty_when_path_is_not_set() -> None:
    assert Environment({}).search_path() == ""


def test_the_data_home_is_xdg_data_home_when_it_is_an_absolute_path(tmp_path: Path) -> None:
    assert Environment({"XDG_DATA_HOME": str(tmp_path / "data")}).data_home() == tmp_path / "data"


@pytest.mark.parametrize("value", ["relative/path", "", "~/data"])
def test_the_data_home_falls_back_when_xdg_data_home_is_not_absolute(
    value: str, home: Path
) -> None:
    assert Environment({"XDG_DATA_HOME": value}).data_home() == home / ".local" / "share"


def test_the_data_home_falls_back_when_xdg_data_home_is_not_set(home: Path) -> None:
    assert Environment({}).data_home() == home / ".local" / "share"


def test_the_home_folder_comes_from_the_mapping_when_xdg_data_home_is_not_usable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "process-home"))
    result = Environment({"HOME": str(tmp_path / "mapped")}).data_home()
    assert result == tmp_path / "mapped" / ".local" / "share"


@pytest.mark.parametrize("variables", [{"HOME": ""}, {}])
def test_an_empty_or_missing_home_falls_back_to_the_process_home(
    variables: dict[str, str], home: Path
) -> None:
    assert Environment(variables).data_home() == home / ".local" / "share"


def test_the_state_home_is_xdg_state_home_when_it_is_an_absolute_path(tmp_path: Path) -> None:
    assert (
        Environment({"XDG_STATE_HOME": str(tmp_path / "state")}).state_home() == tmp_path / "state"
    )


@pytest.mark.parametrize("value", ["relative/path", "", "~/state"])
def test_the_state_home_falls_back_when_xdg_state_home_is_not_absolute(
    value: str, home: Path
) -> None:
    assert Environment({"XDG_STATE_HOME": value}).state_home() == home / ".local" / "state"


def test_the_state_home_falls_back_when_xdg_state_home_is_not_set(home: Path) -> None:
    assert Environment({}).state_home() == home / ".local" / "state"


def test_the_state_home_uses_the_home_of_the_mapping_when_it_is_set(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "process-home"))
    result = Environment({"HOME": str(tmp_path / "mapped")}).state_home()
    assert result == tmp_path / "mapped" / ".local" / "state"


@pytest.mark.parametrize("variables", [{"HOME": ""}, {}], ids=["empty home", "no home"])
def test_the_state_home_uses_the_process_home_when_the_mapping_has_none(
    variables: dict[str, str], home: Path
) -> None:
    assert Environment(variables).state_home() == home / ".local" / "state"


def test_a_variable_is_its_value_as_set() -> None:
    assert Environment({"TQ_TRACE": "1", "OTHER": "x"}).variable("TQ_TRACE") == "1"


def test_a_variable_is_empty_when_it_is_not_set() -> None:
    assert Environment({"OTHER": "x"}).variable("TQ_TRACE") == ""


def test_the_environment_of_this_process_pins_the_state_home_and_clears_the_trace(
    tmp_path: Path,
) -> None:
    environment = Environment.of_this_process()
    assert environment.state_home() == tmp_path / "xdg-state"
    assert environment.variable("TQ_TRACE") == ""


def test_the_environment_of_this_process_reads_the_real_variables(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "somewhere"))
    environment = Environment.of_this_process()
    assert environment.time_zone() == "Asia/Tokyo"
    assert environment.data_home() == tmp_path / "somewhere"


def test_the_environment_of_this_process_has_no_time_zone_when_tz_is_unset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("TZ")
    assert Environment.of_this_process().time_zone() == ""
