"""Tests of ``ConfigurationFile``: reading and checking tq's configuration file (design D5)."""

import os
import tomllib
from datetime import time
from pathlib import Path

import pytest

import tq
from tq.domain.errors import TqError
from tq.domain.settings import Settings
from tq.storage import configuration
from tq.storage.configuration import CONFIGURATION_FILE, ConfigurationError, ConfigurationFile

# The lines of a valid file, keyed by "table.key", in the order of the design's D1.
VALID: dict[str, str] = {
    "project.version": 'version = "1.2.3"',
    "names.command": 'command = "tqx"',
    "names.data_directory": 'data_directory = "tqx-data"',
    "names.database_file": 'database_file = "tqx.db"',
    "names.trace_variable": 'trace_variable = "TQX_TRACE"',
    "names.trace_file": 'trace_file = "tqx-trace.jsonl"',
    "tuning.busy_timeout_seconds": "busy_timeout_seconds = 2.5",
    "tuning.default_due_time": "default_due_time = 18:30:00",
    "tuning.max_ids_per_command": "max_ids_per_command = 7",
    "tuning.watch_interval_seconds": "watch_interval_seconds = 12",
    "tuning.reminder_busy_timeout_seconds": "reminder_busy_timeout_seconds = 0.25",
    "tuning.toast_timeout_seconds": "toast_timeout_seconds = 4",
    "tuning.trace_frames": "trace_frames = 9",
    "names.calendar_credentials_file": 'calendar_credentials_file = "tqx-calendar.json"',
    "tuning.calendar_timeout_seconds": "calendar_timeout_seconds = 11",
    "tuning.calendar_sign_in_seconds": "calendar_sign_in_seconds = 222",
    "tuning.calendar_max_read_bytes": "calendar_max_read_bytes = 3333",
}

CALENDAR_WHOLE_KEYS = [
    "calendar_timeout_seconds",
    "calendar_sign_in_seconds",
    "calendar_max_read_bytes",
]

NEW_TUNING_KEYS = [
    "watch_interval_seconds",
    "reminder_busy_timeout_seconds",
    "toast_timeout_seconds",
]


def toml_text(**changes: str | None) -> str:
    """Build a file's text from ``VALID``; a change replaces the line, ``None`` drops it.

    Keys are written with ``__`` for the dot, such as ``tuning__max_ids_per_command``.
    """
    lines = dict(VALID)
    for key, line in changes.items():
        name = key.replace("__", ".")
        if line is None:
            del lines[name]
        else:
            lines[name] = line
    text = ""
    for table in ("project", "names", "tuning"):
        text += f"[{table}]\n"
        for name, line in lines.items():
            if name.startswith(f"{table}."):
                text += line + "\n"
    return text


def write(tmp_path: Path, text: str) -> Path:
    """Write ``text`` to a configuration file in the test's folder and return its path."""
    path = tmp_path / "config.toml"
    path.write_text(text, encoding="utf-8")
    return path


def problem_of(path: Path) -> str:
    """Read the file at ``path``, expect a ConfigurationError, and return its whole message."""
    with pytest.raises(ConfigurationError) as caught:
        ConfigurationFile(path).read()
    return str(caught.value)


def message(path: Path, problem: str) -> str:
    """The message the design gives for ``problem`` of the file at ``path``."""
    return f"cannot use the configuration file {path}: {problem}"


def test_a_valid_file_reads_into_settings(tmp_path: Path) -> None:
    settings = ConfigurationFile(write(tmp_path, toml_text())).read()
    assert settings == Settings(
        version="1.2.3",
        command="tqx",
        data_directory="tqx-data",
        database_file="tqx.db",
        busy_timeout_seconds=2.5,
        default_due_time=time(18, 30),
        max_ids_per_command=7,
        watch_interval_seconds=12.0,
        reminder_busy_timeout_seconds=0.25,
        toast_timeout_seconds=4.0,
        trace_variable="TQX_TRACE",
        trace_file="tqx-trace.jsonl",
        trace_frames=9,
        calendar_credentials_file="tqx-calendar.json",
        calendar_timeout_seconds=11,
        calendar_sign_in_seconds=222,
        calendar_max_read_bytes=3333,
    )


@pytest.mark.parametrize("key", CALENDAR_WHOLE_KEYS)
@pytest.mark.parametrize("line", ["= 0", "= -3", "= 1.5", '= "10"', "= true", "= false", "= []"])
def test_a_calendar_tuning_value_that_is_not_a_whole_number_of_one_or_more_is_reported(
    key: str, line: str, tmp_path: Path
) -> None:
    path = write(tmp_path, toml_text(**{f"tuning__{key}": f"{key} {line}"}))
    assert problem_of(path) == message(path, f"tuning.{key} must be a whole number of 1 or more")


@pytest.mark.parametrize("key", CALENDAR_WHOLE_KEYS)
def test_a_calendar_tuning_value_of_exactly_one_is_accepted(key: str, tmp_path: Path) -> None:
    path = write(tmp_path, toml_text(**{f"tuning__{key}": f"{key} = 1"}))
    assert getattr(ConfigurationFile(path).read(), key) == 1


@pytest.mark.parametrize("line", ['= ""', "= 5", "= true"])
def test_a_calendar_credentials_name_that_is_not_text_with_content_is_reported(
    line: str, tmp_path: Path
) -> None:
    path = write(
        tmp_path, toml_text(names__calendar_credentials_file=f"calendar_credentials_file {line}")
    )
    assert problem_of(path) == message(
        path, "names.calendar_credentials_file must be text that is not empty"
    )


@pytest.mark.parametrize("key", NEW_TUNING_KEYS)
def test_a_whole_new_tuning_value_is_stored_as_a_float(key: str, tmp_path: Path) -> None:
    path = write(tmp_path, toml_text(**{f"tuning__{key}": f"{key} = 5"}))
    value = getattr(ConfigurationFile(path).read(), key)
    assert value == 5.0
    assert isinstance(value, float)


@pytest.mark.parametrize("key", NEW_TUNING_KEYS)
@pytest.mark.parametrize(
    "line",
    ["= 0", "= -1", "= -0.5", '= "5"', "= true", "= false", "= []", "= inf", "= nan"],
)
def test_a_new_tuning_value_that_is_not_a_number_above_zero_is_reported(
    key: str, line: str, tmp_path: Path
) -> None:
    path = write(tmp_path, toml_text(**{f"tuning__{key}": f"{key} {line}"}))
    assert problem_of(path) == message(path, f"tuning.{key} must be a number above 0")


def test_the_path_of_the_file_is_the_one_given(tmp_path: Path) -> None:
    path = tmp_path / "elsewhere.toml"
    assert ConfigurationFile(path).path == path


def test_a_whole_busy_timeout_is_stored_as_a_float(tmp_path: Path) -> None:
    path = write(tmp_path, toml_text(tuning__busy_timeout_seconds="busy_timeout_seconds = 5"))
    timeout = ConfigurationFile(path).read().busy_timeout_seconds
    assert timeout == 5.0
    assert isinstance(timeout, float)


def test_a_default_due_time_keeps_its_seconds(tmp_path: Path) -> None:
    path = write(tmp_path, toml_text(tuning__default_due_time="default_due_time = 07:05:09"))
    assert ConfigurationFile(path).read().default_due_time == time(7, 5, 9)


def test_a_max_ids_of_exactly_one_is_accepted(tmp_path: Path) -> None:
    path = write(tmp_path, toml_text(tuning__max_ids_per_command="max_ids_per_command = 1"))
    assert ConfigurationFile(path).read().max_ids_per_command == 1


def test_the_configuration_error_is_a_tq_error_with_the_design_message(tmp_path: Path) -> None:
    error = ConfigurationError(tmp_path / "c.toml", "it does not exist")
    assert isinstance(error, TqError)
    assert (
        str(error) == f"cannot use the configuration file {tmp_path / 'c.toml'}: it does not exist"
    )


def test_a_missing_file_is_reported(tmp_path: Path) -> None:
    path = tmp_path / "no-such.toml"
    assert problem_of(path) == message(path, "it does not exist")


def test_a_folder_in_place_of_the_file_is_reported_with_the_system_reason(tmp_path: Path) -> None:
    path = tmp_path / "folder"
    path.mkdir()
    assert os.strerror(21) == "Is a directory"  # EISDIR, so the literal below is its reason
    assert problem_of(path) == message(path, "it cannot be read, is a directory")


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file permissions")
def test_a_file_that_may_not_be_read_is_reported_with_the_system_reason(tmp_path: Path) -> None:
    path = write(tmp_path, toml_text())
    path.chmod(0)
    try:
        assert problem_of(path) == message(path, "it cannot be read, permission denied")
    finally:
        path.chmod(0o600)


def test_text_that_is_not_toml_is_reported_with_the_parsers_message(tmp_path: Path) -> None:
    text = "version = \n"
    path = write(tmp_path, text)
    with pytest.raises(tomllib.TOMLDecodeError) as parser:
        tomllib.loads(text)
    reason = str(parser.value)
    lowered = reason[0].lower() + reason[1:]
    assert problem_of(path) == message(path, f"it is not valid TOML, {lowered}")
    assert lowered != reason  # the sample's message starts with a capital, so the rule is seen


def test_bytes_that_are_not_utf8_text_are_reported_as_such(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_bytes(b'[project]\nversion = "\xff"\n')
    assert problem_of(path) == message(path, "it is not valid TOML, its bytes are not UTF-8 text")


def test_an_integer_too_long_to_convert_is_reported_as_not_valid_toml(tmp_path: Path) -> None:
    path = write(tmp_path, "x = " + "1" * 5000 + "\n")
    problem = problem_of(path)
    assert problem.startswith(message(path, "it is not valid TOML, exceeds the limit"))
    assert "\n" not in problem


@pytest.mark.parametrize(
    "key",
    [
        "project.version",
        "names.command",
        "names.data_directory",
        "names.database_file",
        "names.trace_variable",
        "names.trace_file",
        "tuning.busy_timeout_seconds",
        "tuning.default_due_time",
        "tuning.max_ids_per_command",
        "tuning.watch_interval_seconds",
        "tuning.reminder_busy_timeout_seconds",
        "tuning.toast_timeout_seconds",
        "tuning.trace_frames",
        "names.calendar_credentials_file",
        "tuning.calendar_timeout_seconds",
        "tuning.calendar_sign_in_seconds",
        "tuning.calendar_max_read_bytes",
    ],
)
def test_a_missing_key_is_named_with_its_table(key: str, tmp_path: Path) -> None:
    path = write(tmp_path, toml_text(**{key.replace(".", "__"): None}))
    assert problem_of(path) == message(path, f"{key} is missing")


def test_a_missing_table_names_its_first_key(tmp_path: Path) -> None:
    path = write(tmp_path, "[project]\n" + VALID["project.version"] + "\n")
    assert problem_of(path) == message(path, "names.command is missing")


def test_an_empty_file_reports_the_first_key_in_the_order_of_the_design(tmp_path: Path) -> None:
    path = write(tmp_path, "")
    assert problem_of(path) == message(path, "project.version is missing")


def test_a_missing_key_is_reported_before_an_invalid_value_in_an_earlier_key(
    tmp_path: Path,
) -> None:
    text = toml_text(project__version='version = ""', tuning__max_ids_per_command=None)
    path = write(tmp_path, text)
    assert problem_of(path) == message(path, "tuning.max_ids_per_command is missing")


@pytest.mark.parametrize(
    ("key", "line"),
    [
        ("project.version", 'version = ""'),
        ("project.version", "version = 1"),
        ("names.command", 'command = ""'),
        ("names.command", "command = 5"),
        ("names.data_directory", 'data_directory = ""'),
        ("names.data_directory", "data_directory = true"),
        ("names.database_file", 'database_file = ""'),
        ("names.database_file", "database_file = 1.5"),
    ],
)
def test_a_name_or_version_that_is_not_text_with_content_is_reported(
    key: str, line: str, tmp_path: Path
) -> None:
    path = write(tmp_path, toml_text(**{key.replace(".", "__"): line}))
    assert problem_of(path) == message(path, f"{key} must be text that is not empty")


@pytest.mark.parametrize(
    "line",
    [
        "= 0",
        "= -1",
        "= -0.5",
        '= "5"',
        "= true",
        "= false",
        "= []",
        "= inf",
        "= nan",
        "= 1" + "0" * 400,
    ],
    ids=lambda line: line if len(line) < 10 else "= 1 and 400 zeros",
)
def test_a_busy_timeout_that_is_not_a_number_above_zero_is_reported(
    line: str, tmp_path: Path
) -> None:
    path = write(tmp_path, toml_text(tuning__busy_timeout_seconds=f"busy_timeout_seconds {line}"))
    assert problem_of(path) == message(path, "tuning.busy_timeout_seconds must be a number above 0")


@pytest.mark.parametrize(
    "line",
    ['= "09:00:00"', "= 9", "= 1979-05-27T09:00:00", "= 1979-05-27", "= true"],
)
def test_a_default_due_time_that_is_not_a_local_time_is_reported(line: str, tmp_path: Path) -> None:
    path = write(tmp_path, toml_text(tuning__default_due_time=f"default_due_time {line}"))
    assert problem_of(path) == message(
        path, "tuning.default_due_time must be a time of day, such as 09:00:00"
    )


@pytest.mark.parametrize("line", ["= 0", "= -3", "= 1.5", '= "10"', "= true", "= false"])
def test_a_max_ids_that_is_not_a_whole_number_of_one_or_more_is_reported(
    line: str, tmp_path: Path
) -> None:
    path = write(tmp_path, toml_text(tuning__max_ids_per_command=f"max_ids_per_command {line}"))
    assert problem_of(path) == message(
        path, "tuning.max_ids_per_command must be a whole number of 1 or more"
    )


def test_invalid_values_are_reported_in_the_order_of_the_design(tmp_path: Path) -> None:
    text = toml_text(
        tuning__busy_timeout_seconds="busy_timeout_seconds = 0",
        tuning__max_ids_per_command="max_ids_per_command = 0",
    )
    path = write(tmp_path, text)
    assert problem_of(path) == message(path, "tuning.busy_timeout_seconds must be a number above 0")


def test_the_default_path_is_looked_up_when_it_is_called(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = write(tmp_path, toml_text())
    monkeypatch.setattr(configuration, "CONFIGURATION_FILE", path)
    file = ConfigurationFile()
    assert file.path == path
    assert file.read().command == "tqx"


def test_the_default_path_is_the_configuration_file_that_ships_with_the_package() -> None:
    assert ConfigurationFile().path == CONFIGURATION_FILE
    assert Path(tq.__file__).resolve().parent / "config.toml" == CONFIGURATION_FILE


def test_the_real_configuration_file_reads_into_the_expected_values() -> None:
    settings = ConfigurationFile().read()
    values = tomllib.loads(CONFIGURATION_FILE.read_text(encoding="utf-8"))
    assert settings.version.strip() != ""
    assert settings.version == values["project"]["version"]
    assert settings.command == values["names"]["command"]
    assert settings.data_directory == values["names"]["data_directory"]
    assert settings.database_file == values["names"]["database_file"]
    assert settings.busy_timeout_seconds == values["tuning"]["busy_timeout_seconds"]
    assert settings.default_due_time == values["tuning"]["default_due_time"]
    assert settings.max_ids_per_command == values["tuning"]["max_ids_per_command"]
    assert settings.watch_interval_seconds == values["tuning"]["watch_interval_seconds"]
    assert (
        settings.reminder_busy_timeout_seconds == values["tuning"]["reminder_busy_timeout_seconds"]
    )
    assert settings.toast_timeout_seconds == values["tuning"]["toast_timeout_seconds"]
    assert settings.trace_variable == values["names"]["trace_variable"]
    assert settings.trace_file == values["names"]["trace_file"]
    assert settings.trace_frames == values["tuning"]["trace_frames"]
    assert settings.calendar_credentials_file == values["names"]["calendar_credentials_file"]
    assert settings.calendar_timeout_seconds == values["tuning"]["calendar_timeout_seconds"]
    assert settings.calendar_sign_in_seconds == values["tuning"]["calendar_sign_in_seconds"]
    assert settings.calendar_max_read_bytes == values["tuning"]["calendar_max_read_bytes"]


def test_the_real_configuration_file_holds_the_designed_calendar_values() -> None:
    settings = ConfigurationFile().read()
    assert settings.calendar_credentials_file == "google-calendar.json"
    assert settings.calendar_timeout_seconds == 10
    assert settings.calendar_sign_in_seconds == 300
    assert settings.calendar_max_read_bytes == 65536


def test_the_real_configuration_file_names_the_trace_as_the_design_says() -> None:
    settings = ConfigurationFile().read()
    assert settings.trace_variable == "TQ_TRACE"
    assert settings.trace_file == "trace.jsonl"
    assert settings.trace_frames == 30
