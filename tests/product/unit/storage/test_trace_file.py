"""Tests of the trace file: its target, appending, errors and run id (design D1, D3, D5, D6)."""

import os
import re
import stat
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.errors import TqError
from tq.domain.quoting import quoted
from tq.storage.environment import Environment
from tq.storage.trace_file import (
    TraceNotWrittenError,
    TraceSettingError,
    TraceTarget,
    append_line,
    new_run_id,
    trace_target,
)

SETTINGS = configured_settings()
NAME = SETTINGS.trace_variable


@pytest.fixture
def open_umask() -> Iterator[None]:
    """Run with umask 0, so a mode on disk is the mode the code asked for."""
    old = os.umask(0)
    yield
    os.umask(old)


def mode_of(path: Path) -> int:
    """The permission bits of ``path``."""
    return stat.S_IMODE(path.stat().st_mode)


# trace_target


def test_one_names_the_trace_file_in_the_state_home_and_makes_its_folders(tmp_path: Path) -> None:
    environment = Environment({NAME: "1", "XDG_STATE_HOME": str(tmp_path / "state")})
    expected = tmp_path / "state" / SETTINGS.data_directory / SETTINGS.trace_file
    assert trace_target(environment, SETTINGS) == TraceTarget(expected, True)


def test_one_without_a_state_home_uses_the_local_state_of_the_home_folder(tmp_path: Path) -> None:
    environment = Environment({NAME: "1", "HOME": str(tmp_path / "h")})
    expected = tmp_path / "h" / ".local" / "state" / SETTINGS.data_directory / SETTINGS.trace_file
    assert trace_target(environment, SETTINGS) == TraceTarget(expected, True)


def test_an_absolute_path_is_the_file_and_its_folder_is_not_made(tmp_path: Path) -> None:
    environment = Environment({NAME: str(tmp_path / "agent.jsonl")})
    assert trace_target(environment, SETTINGS) == TraceTarget(tmp_path / "agent.jsonl", False)


@pytest.mark.parametrize("value", [None, "", "0"], ids=["not set", "empty", "zero"])
def test_unset_empty_and_zero_mean_no_trace(value: str | None) -> None:
    variables = {} if value is None else {NAME: value}
    assert trace_target(Environment(variables), SETTINGS) is None


def test_the_variable_read_is_the_one_the_settings_name(tmp_path: Path) -> None:
    settings = replace(SETTINGS, trace_variable="OTHER_TRACE")
    environment = Environment({"OTHER_TRACE": str(tmp_path / "a.jsonl"), NAME: "0"})
    assert trace_target(environment, settings) == TraceTarget(tmp_path / "a.jsonl", False)


def test_the_file_name_and_folder_come_from_the_settings(tmp_path: Path) -> None:
    settings = replace(SETTINGS, trace_file="x.log", data_directory="xdir")
    environment = Environment({NAME: "1", "XDG_STATE_HOME": str(tmp_path)})
    assert trace_target(environment, settings) == TraceTarget(tmp_path / "xdir" / "x.log", True)


@pytest.mark.parametrize("value", ["true", "trace.jsonl", "yes", "00"])
def test_any_other_value_is_refused_with_the_warning_text(value: str) -> None:
    with pytest.raises(TraceSettingError) as caught:
        trace_target(Environment({NAME: value}), SETTINGS)
    assert str(caught.value) == (
        f"{NAME} is {quoted(value)}, which is not understood; set it to 1 or an absolute "
        "file path to trace, or to 0 for no trace."
    )


def test_the_unknown_value_warning_has_the_text_of_the_spec() -> None:
    error = TraceSettingError("TQ_TRACE", "true")
    assert isinstance(error, TqError)
    assert str(error) == (
        "TQ_TRACE is 'true', which is not understood; set it to 1 or an absolute file path "
        "to trace, or to 0 for no trace."
    )


# append_line


def test_a_line_is_appended_with_a_newline_after_what_the_file_holds(tmp_path: Path) -> None:
    path = tmp_path / "t.jsonl"
    path.write_text("old\n", encoding="utf-8")
    append_line(TraceTarget(path, False), "one")
    append_line(TraceTarget(path, False), "two")
    assert path.read_text(encoding="utf-8") == "old\none\ntwo\n"


def test_a_new_file_is_readable_and_writable_by_its_owner_only(
    tmp_path: Path, open_umask: None
) -> None:
    path = tmp_path / "t.jsonl"
    append_line(TraceTarget(path, False), "one")
    assert mode_of(path) == 0o600


def test_the_mode_of_an_existing_file_is_left_alone(tmp_path: Path, open_umask: None) -> None:
    path = tmp_path / "t.jsonl"
    path.write_text("old\n", encoding="utf-8")
    path.chmod(0o644)
    append_line(TraceTarget(path, False), "one")
    assert mode_of(path) == 0o644


def test_the_missing_folders_of_the_state_home_target_are_made_owner_only(
    tmp_path: Path, open_umask: None
) -> None:
    path = tmp_path / "state" / "tq" / "trace.jsonl"
    append_line(TraceTarget(path, True), "one")
    assert path.read_text(encoding="utf-8") == "one\n"
    assert mode_of(path.parent) == 0o700
    assert mode_of(path) == 0o600


def test_an_existing_folder_of_the_state_home_target_is_left_as_it_is(
    tmp_path: Path, open_umask: None
) -> None:
    folder = tmp_path / "tq"
    folder.mkdir(mode=0o755)
    append_line(TraceTarget(folder / "trace.jsonl", True), "one")
    assert mode_of(folder) == 0o755


def trace_error(target: TraceTarget) -> str:
    """Append to ``target``, expect a ``TraceNotWrittenError`` and return its text."""
    with pytest.raises(TraceNotWrittenError) as caught:
        append_line(target, "one")
    assert isinstance(caught.value, TqError)
    return str(caught.value)


def not_written(path: Path, reason: str) -> str:
    """The warning text for a trace file that could not be written."""
    return (
        f"cannot write the trace file {quoted(str(path))}: {reason}; "
        "the command itself is not affected."
    )


def test_a_missing_folder_is_not_made_for_an_absolute_path(tmp_path: Path) -> None:
    path = tmp_path / "missing" / "t.jsonl"
    assert trace_error(TraceTarget(path, False)) == not_written(path, "no such file or directory")
    assert not path.parent.exists()


def test_a_folder_in_place_of_the_file_is_reported_as_a_directory(tmp_path: Path) -> None:
    assert trace_error(TraceTarget(tmp_path, False)) == not_written(tmp_path, "is a directory")


def test_a_plain_file_in_place_of_the_trace_folder_is_reported_as_not_a_directory(
    tmp_path: Path,
) -> None:
    """Rules out: the reason of another failure, or a raw FileExistsError, for a file named tq."""
    (tmp_path / "tq").write_text("", encoding="utf-8")
    path = tmp_path / "tq" / "trace.jsonl"
    assert trace_error(TraceTarget(path, True)) == not_written(path, "not a directory")


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file permissions")
def test_a_file_that_may_not_be_written_is_reported_as_permission_denied(tmp_path: Path) -> None:
    path = tmp_path / "t.jsonl"
    path.write_text("", encoding="utf-8")
    path.chmod(0o400)
    assert trace_error(TraceTarget(path, False)) == not_written(path, "permission denied")


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file permissions")
def test_a_folder_that_cannot_be_made_is_reported_as_permission_denied(tmp_path: Path) -> None:
    locked = tmp_path / "locked"
    locked.mkdir(mode=0o500)
    path = locked / "tq" / "trace.jsonl"
    try:
        assert trace_error(TraceTarget(path, True)) == not_written(path, "permission denied")
    finally:
        locked.chmod(0o700)


def test_the_error_text_names_the_quoted_path_and_the_reason() -> None:
    error = TraceNotWrittenError(Path("/a/b.jsonl"), "disk full")
    assert str(error) == (
        "cannot write the trace file '/a/b.jsonl': disk full; the command itself is not affected."
    )


# new_run_id


def test_a_run_id_is_twelve_lowercase_hex_characters() -> None:
    assert re.fullmatch(r"[0-9a-f]{12}", new_run_id())


def test_two_run_ids_differ() -> None:
    assert new_run_id() != new_run_id()
