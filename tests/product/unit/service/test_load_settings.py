"""Tests of ``load_settings``: the service function that reads the configuration file."""

from datetime import time
from pathlib import Path

import pytest

from tq.domain.settings import Settings
from tq.service.settings import load_settings
from tq.storage import configuration
from tq.storage.configuration import ConfigurationError, ConfigurationFile

VALID = """\
[project]
version = "4.5.6"
[names]
command = "tqx"
data_directory = "tqx-data"
database_file = "tqx.db"
trace_variable = "TQX_TRACE"
trace_file = "tqx-trace.jsonl"
calendar_credentials_file = "tqx-calendar.json"
[tuning]
busy_timeout_seconds = 3
default_due_time = 08:15:00
max_ids_per_command = 12
watch_interval_seconds = 45
reminder_busy_timeout_seconds = 0.5
toast_timeout_seconds = 15
trace_frames = 8
calendar_timeout_seconds = 11
calendar_sign_in_seconds = 222
calendar_max_read_bytes = 3333
"""


def test_the_settings_are_the_values_of_the_configuration_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "config.toml"
    path.write_text(VALID, encoding="utf-8")
    monkeypatch.setattr(configuration, "CONFIGURATION_FILE", path)
    assert load_settings() == Settings(
        version="4.5.6",
        command="tqx",
        data_directory="tqx-data",
        database_file="tqx.db",
        busy_timeout_seconds=3.0,
        default_due_time=time(8, 15),
        max_ids_per_command=12,
        watch_interval_seconds=45.0,
        reminder_busy_timeout_seconds=0.5,
        toast_timeout_seconds=15.0,
        trace_variable="TQX_TRACE",
        trace_file="tqx-trace.jsonl",
        trace_frames=8,
        calendar_credentials_file="tqx-calendar.json",
        calendar_timeout_seconds=11,
        calendar_sign_in_seconds=222,
        calendar_max_read_bytes=3333,
    )


def test_a_missing_configuration_file_raises_the_configuration_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "no-such.toml"
    monkeypatch.setattr(configuration, "CONFIGURATION_FILE", path)
    with pytest.raises(ConfigurationError) as caught:
        load_settings()
    assert str(caught.value) == (f"cannot use the configuration file {path}: it does not exist")


def test_the_settings_of_the_real_installation_are_those_of_its_file() -> None:
    assert load_settings() == ConfigurationFile().read()
