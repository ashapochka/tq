"""Unit tests of ``Tracer``: when a line is written, and the one warning when it cannot be."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.command_summary import CommandSummary
from tq.domain.errors import TqError
from tq.service.tracing import Tracer
from tq.storage.environment import Environment

LIST = CommandSummary("list", (), (), 0)
SETTINGS = configured_settings()
NAME = SETTINGS.trace_variable
STARTED = datetime(2026, 12, 14, 10, 15, 30, 123000, tzinfo=UTC)
LATER = STARTED + timedelta(seconds=45)
UNKNOWN_VALUE_WARNING = (
    "TQ_TRACE is 'true', which is not understood; set it to 1 or an absolute file path "
    "to trace, or to 0 for no trace."
)


def not_written(path: Path | str, reason: str) -> str:
    """The warning text for a trace file that could not be written."""
    return f"cannot write the trace file '{path}': {reason}; the command itself is not affected."


def tracer_for(
    tmp_path: Path, value: str | None, summary: CommandSummary = LIST
) -> tuple[Tracer, Path]:
    """A tracer on an environment holding ``value`` for ``TQ_TRACE``; also the state home."""
    state_home = tmp_path / "state"
    variables = {"XDG_STATE_HOME": str(state_home), "XDG_DATA_HOME": str(tmp_path / "data")}
    if value is not None:
        variables[NAME] = value
    return Tracer.for_environment(Environment(variables), summary, STARTED, SETTINGS), state_home


def lines_of(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_a_tracer_with_tracing_off_writes_nothing_and_says_nothing(tmp_path: Path) -> None:
    """Rules out: a line or a warning for an unset variable."""
    tracer, state_home = tracer_for(tmp_path, None)
    results = [
        tracer.start(STARTED),
        tracer.check_failed(LATER, TqError("busy")),
        tracer.finish(0),
    ]
    assert results == [None, None, None]
    assert not state_home.exists()


@pytest.mark.parametrize("value", ["", "0"])
def test_an_empty_or_zero_value_writes_nothing_and_says_nothing(tmp_path: Path, value: str) -> None:
    """Rules out: a warning, or a trace, for the two values that mean off."""
    tracer, state_home = tracer_for(tmp_path, value)
    assert tracer.finish(0) is None
    assert not state_home.exists()


def test_finish_writes_one_exit_line_in_the_state_home(tmp_path: Path) -> None:
    """Rules out: no line, a wrong file, a line without the exit status."""
    tracer, state_home = tracer_for(tmp_path, "1", CommandSummary("done", (), (99,), 0))
    assert tracer.finish(1, TqError("There is no task #99.")) is None
    (line,) = lines_of(state_home / SETTINGS.data_directory / SETTINGS.trace_file)
    assert line["event"] == "exit"
    assert line["cmd"] == "done"
    assert line["ids"] == [99]
    assert line["exit"] == 1
    assert line["error"] == {"kind": "TqError", "message": "There is no task #99."}


def test_the_line_names_the_data_folder_and_the_start_time(tmp_path: Path) -> None:
    """Rules out: the data home instead of its tq folder; the finish time for the start time."""
    tracer, state_home = tracer_for(tmp_path, "1")
    tracer.finish(0)
    (line,) = lines_of(state_home / SETTINGS.data_directory / SETTINGS.trace_file)
    assert line["data"] == str(tmp_path / "data" / SETTINGS.data_directory)
    assert line["ts"] == "2026-12-14T10:15:30.123Z"


def test_stop_at_sets_the_time_of_the_exit_line(tmp_path: Path) -> None:
    """Rules out: an exit line that keeps the start time after stop_at."""
    tracer, state_home = tracer_for(tmp_path, "1")
    tracer.stop_at(LATER)
    tracer.finish(0)
    (line,) = lines_of(state_home / SETTINGS.data_directory / SETTINGS.trace_file)
    assert line["ts"] == "2026-12-14T10:16:15.123Z"


def test_a_start_line_keeps_its_own_time_after_stop_at(tmp_path: Path) -> None:
    """Rules out: stop_at changing the time of a start line."""
    target = tmp_path / "stop.jsonl"
    tracer, _ = tracer_for(tmp_path, str(target))
    tracer.stop_at(LATER)
    tracer.start(STARTED)
    start = lines_of(target)[0]
    assert start["ts"] == "2026-12-14T10:15:30.123Z"


def test_an_absolute_path_receives_the_lines(tmp_path: Path) -> None:
    """Rules out: lines written to the state home when the variable names a file."""
    target = tmp_path / "agent.jsonl"
    tracer, state_home = tracer_for(tmp_path, str(target))
    tracer.finish(0)
    assert [line["cmd"] for line in lines_of(target)] == ["list"]
    assert not state_home.exists()


def test_start_check_and_finish_share_one_run_and_use_their_own_times(tmp_path: Path) -> None:
    """Rules out: a new run id per line; the finish time on a start line; an exit on a start."""
    target = tmp_path / "watch.jsonl"
    tracer, _ = tracer_for(tmp_path, str(target), CommandSummary("watch", (), (), 0))
    assert tracer.start(STARTED) is None
    assert tracer.check_failed(LATER, TqError("busy")) is None
    assert tracer.finish(0) is None
    start, check, exit_line = lines_of(target)
    assert [line["event"] for line in (start, check, exit_line)] == ["start", "check", "exit"]
    assert len({line["run"] for line in (start, check, exit_line)}) == 1
    assert (start["ts"], check["ts"]) == ("2026-12-14T10:15:30.123Z", "2026-12-14T10:16:15.123Z")
    assert "exit" not in start
    assert "exit" not in check
    assert check["error"] == {"kind": "TqError", "message": "busy"}


def test_each_tracer_has_its_own_run(tmp_path: Path) -> None:
    """Rules out: a run id shared by two processes."""
    target = tmp_path / "two.jsonl"
    for _ in range(2):
        tracer, _state = tracer_for(tmp_path, str(target))
        tracer.finish(0)
    first, second = lines_of(target)
    assert first["run"] != second["run"]


def test_an_unknown_value_gives_the_warning_once_and_no_line(tmp_path: Path) -> None:
    """Rules out: no warning, a warning on every call, a trace written despite the value."""
    tracer, state_home = tracer_for(tmp_path, "true")
    assert tracer.start(STARTED) == UNKNOWN_VALUE_WARNING
    assert tracer.check_failed(LATER, TqError("busy")) is None
    assert tracer.finish(0) is None
    assert not state_home.exists()


def test_a_relative_path_names_itself_in_the_warning(tmp_path: Path) -> None:
    """Rules out: a relative path taken as a file name."""
    tracer, _ = tracer_for(tmp_path, "trace.jsonl")
    assert tracer.finish(0) == UNKNOWN_VALUE_WARNING.replace("'true'", "'trace.jsonl'")
    assert not (tmp_path / "state").exists()


def test_an_unwritable_file_gives_one_warning_and_then_no_more_lines(tmp_path: Path) -> None:
    """Rules out: no warning, a second warning, a retry that writes a later line."""
    target = tmp_path / "missing" / "trace.jsonl"
    tracer, _ = tracer_for(tmp_path, str(target))
    expected = not_written(target, "no such file or directory")
    assert tracer.start(STARTED) == expected
    target.parent.mkdir()  # the folder appears: the process still writes no more lines
    assert tracer.check_failed(LATER, TqError("busy")) is None
    assert tracer.finish(0) is None
    assert not target.exists()


def test_a_folder_named_as_the_file_gives_the_reason_is_a_directory(tmp_path: Path) -> None:
    """Rules out: the reason of another failure, or its first letter kept upper case."""
    tracer, _ = tracer_for(tmp_path, str(tmp_path))
    assert tracer.finish(0) == not_written(tmp_path, "is a directory")


def test_a_line_that_cannot_be_encoded_gives_one_warning_and_writes_nothing(
    tmp_path: Path,
) -> None:
    """Rules out: a ValueError traceback from a huge task ID; a retry that writes a line."""
    target = tmp_path / "huge.jsonl"
    huge = 10**5000 - 1
    tracer, _ = tracer_for(tmp_path, str(target), CommandSummary("done", (), (huge,), 0))
    assert tracer.finish(1) == not_written(target, "the line could not be encoded")
    assert tracer.finish(1) is None
    assert not target.exists()


def test_a_tracer_of_this_process_reads_the_real_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rules out: a tracer that ignores the process environment."""
    target = tmp_path / "process.jsonl"
    monkeypatch.setenv(NAME, str(target))
    tracer = Tracer.for_this_process(CommandSummary("rm", (), (3,), 0), STARTED, SETTINGS)
    assert tracer.finish(0) is None
    (line,) = lines_of(target)
    assert (line["cmd"], line["ids"]) == ("rm", [3])


def test_a_tracer_of_this_process_with_the_variable_unset_does_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rules out: a line written when the process environment holds no variable."""
    monkeypatch.delenv(NAME, raising=False)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    assert Tracer.for_this_process(LIST, STARTED, SETTINGS).finish(0) is None
    assert not (tmp_path / "state").exists()
