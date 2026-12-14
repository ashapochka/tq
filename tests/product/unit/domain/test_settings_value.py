"""Tests of ``Settings``: the frozen value that carries tq's configuration through the layers."""

from dataclasses import FrozenInstanceError, fields, replace
from datetime import time

import pytest

from tq.domain.settings import Settings


def make_settings() -> Settings:
    """Build a settings value with distinct, recognizable values."""
    return Settings(
        version="9.8.7",
        command="tqx",
        data_directory="tqx-data",
        database_file="tqx.db",
        busy_timeout_seconds=2.5,
        default_due_time=time(18, 30),
        max_ids_per_command=7,
        watch_interval_seconds=45.0,
        reminder_busy_timeout_seconds=0.5,
        toast_timeout_seconds=15.0,
        trace_variable="TQX_TRACE",
        trace_file="tqx-trace.jsonl",
        trace_frames=12,
    )


def test_settings_keep_every_value_they_are_given() -> None:
    settings = make_settings()
    assert settings.version == "9.8.7"
    assert settings.command == "tqx"
    assert settings.data_directory == "tqx-data"
    assert settings.database_file == "tqx.db"
    assert settings.busy_timeout_seconds == 2.5
    assert settings.default_due_time == time(18, 30)
    assert settings.max_ids_per_command == 7
    assert settings.watch_interval_seconds == 45.0
    assert settings.reminder_busy_timeout_seconds == 0.5
    assert settings.toast_timeout_seconds == 15.0
    assert settings.trace_variable == "TQX_TRACE"
    assert settings.trace_file == "tqx-trace.jsonl"
    assert settings.trace_frames == 12


def test_settings_have_exactly_the_thirteen_fields_of_the_configuration_file() -> None:
    assert [field.name for field in fields(Settings)] == [
        "version",
        "command",
        "data_directory",
        "database_file",
        "busy_timeout_seconds",
        "default_due_time",
        "max_ids_per_command",
        "watch_interval_seconds",
        "reminder_busy_timeout_seconds",
        "toast_timeout_seconds",
        "trace_variable",
        "trace_file",
        "trace_frames",
    ]


def test_settings_cannot_be_changed_after_they_are_made() -> None:
    settings = make_settings()
    with pytest.raises(FrozenInstanceError):
        settings.command = "other"  # type: ignore[misc]  # the frozen value must refuse this


def test_settings_with_the_same_values_are_equal_and_a_changed_one_is_not() -> None:
    assert make_settings() == make_settings()
    assert replace(make_settings(), max_ids_per_command=8) != make_settings()
