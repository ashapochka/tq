"""Tests of the trace line: the command's summary and the JSON line (design D2, D5, D6)."""

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from typing import Any

from support.configuration import configured_settings
from tq.domain.command_summary import CommandSummary
from tq.domain.errors import TqError, UnknownTaskError
from tq.domain.settings import Settings
from tq.domain.trace import trace_line

SETTINGS = configured_settings()
AT = datetime(2026, 12, 14, 10, 15, 30, 123000, tzinfo=UTC)
EMPTY = CommandSummary(command="", options=(), ids=(), words=0)


def parsed(line: str) -> dict[str, Any]:
    """Read a trace line back as an object (keys stay in the order written)."""
    result: dict[str, Any] = json.loads(line)
    return result


def caught(error: BaseException) -> BaseException:
    """Raise ``error`` and catch it, so it carries a traceback."""
    try:
        raise error
    except BaseException as result:
        return result


def line_of(
    error: BaseException | None = None,
    summary: CommandSummary = EMPTY,
    settings: Settings = SETTINGS,
    exit_status: int | None = 1,
    event: str = "exit",
) -> dict[str, Any]:
    """Build an exit line and read it back."""
    return parsed(
        trace_line(event, AT, "3f9a1c0d7b2e", "/d/tq", summary, settings, exit_status, error)
    )


# trace_line


def test_a_refusal_line_is_the_compact_json_of_the_design() -> None:
    summary = CommandSummary("done", (), (99,), 0)
    line = trace_line(
        "exit", AT, "3f9a1c0d7b2e", "/d/tq", summary, SETTINGS, 1, UnknownTaskError([99])
    )
    assert line == (
        f'{{"v":1,"ts":"2026-12-14T10:15:30.123Z","run":"3f9a1c0d7b2e","tq":"{SETTINGS.version}",'
        '"event":"exit","data":"/d/tq","cmd":"done","options":[],"ids":[99],"words":0,"exit":1,'
        '"error":{"kind":"UnknownTaskError","message":"There is no task #99."}}'
    )


def test_a_line_without_exit_or_error_leaves_those_keys_out() -> None:
    line = trace_line("start", AT, "3f9a1c0d7b2e", "/d/tq", EMPTY, SETTINGS)
    assert list(parsed(line)) == [
        "v",
        "ts",
        "run",
        "tq",
        "event",
        "data",
        "cmd",
        "options",
        "ids",
        "words",
    ]


def test_an_exit_line_has_the_exit_status_and_no_error_when_none_is_given() -> None:
    result = line_of(exit_status=130)
    assert result["exit"] == 130
    assert "error" not in result


def test_an_exit_line_with_status_zero_and_no_error_has_no_error_key() -> None:
    result = line_of(exit_status=0)
    assert result["exit"] == 0
    assert "error" not in result


def test_a_usage_exit_status_without_an_error_object_gives_the_usage_kind_only() -> None:
    assert line_of(exit_status=2, error=None)["error"] == {"kind": "usage"}


def test_the_time_is_written_in_utc_to_the_millisecond() -> None:
    kyiv = datetime(2026, 12, 14, 12, 15, 30, 123456, tzinfo=timezone(timedelta(hours=2)))
    line = trace_line("exit", kyiv, "3f9a1c0d7b2e", "/d/tq", EMPTY, SETTINGS, 0)
    assert parsed(line)["ts"] == "2026-12-14T10:15:30.123Z"


def test_the_error_of_a_chained_refusal_has_its_cause_one_level_deep() -> None:
    try:
        try:
            raise ValueError("inner text")
        except ValueError as inner:
            raise TqError("outer text") from inner
    except TqError as refusal:
        error = line_of(refusal)["error"]
    assert error == {
        "kind": "TqError",
        "message": "outer text",
        "cause": {"kind": "ValueError", "message": "inner text"},
    }


def test_an_error_without_a_cause_has_no_cause_key() -> None:
    assert "cause" not in line_of(caught(TqError("x")))["error"]


def test_a_refusal_has_no_traceback() -> None:
    assert "traceback" not in line_of(caught(TqError("x")))["error"]


def test_a_lone_surrogate_in_a_message_gives_a_valid_ascii_line() -> None:
    line = trace_line(
        "exit", AT, "3f9a1c0d7b2e", "/d/tq", EMPTY, SETTINGS, 1, TqError("bad \udcff")
    )
    assert line.isascii()
    assert parsed(line)["error"]["message"] == "bad \udcff"


def test_a_message_with_other_non_ascii_text_is_written_as_ascii() -> None:
    line = trace_line("exit", AT, "3f9a1c0d7b2e", "/d/tq", EMPTY, SETTINGS, 1, TqError("café"))
    assert line.isascii()
    assert parsed(line)["error"]["message"] == "café"


def raise_from_tq_file() -> None:
    """Raise from code whose file name looks like one of tq's own files."""
    source = compile(
        "def failing():\n    raise RuntimeError('boom')\n", "/x/src/tq/service/tasks.py", "exec"
    )
    scope: dict[str, Any] = {}
    exec(source, scope)  # builds a frame with a tq file name for the test
    scope["failing"]()


def test_a_crash_has_its_message_and_frames_with_tq_files_cut_at_the_package() -> None:
    try:
        raise_from_tq_file()
    except RuntimeError as crash:
        error = line_of(crash)["error"]
    assert error["kind"] == "RuntimeError"
    assert error["message"] == "boom"
    frames = error["traceback"]
    assert frames[-1] == "tq/service/tasks.py:2 in failing"
    assert frames[-2].startswith("test_trace.py:")
    assert frames[-2].endswith(" in raise_from_tq_file")


def test_a_frame_from_a_file_outside_tq_keeps_only_its_file_name() -> None:
    """Coverage: trace.py `_frame` `if found and ...`; rules out a path cut at the package folder.

    The made-up path holds ``/tq/`` (the checkout's folder) but no tq layer after it.
    """
    source = compile(
        "def failing():\n    raise RuntimeError('boom')\n",
        "/home/u/tq/.venv/lib/python3.13/site-packages/other/mod.py",
        "exec",
    )
    scope: dict[str, Any] = {}
    exec(source, scope)  # builds a frame with a file name outside tq's layers
    try:
        scope["failing"]()
    except RuntimeError as crash:
        frames = line_of(crash)["error"]["traceback"]
    assert frames[-1] == "mod.py:2 in failing"


def test_the_crash_frames_come_in_order_with_the_outermost_first() -> None:
    try:
        raise_from_tq_file()
    except RuntimeError as crash:
        frames = line_of(crash)["error"]["traceback"]
    names = [frame.rsplit(" in ", 1)[1] for frame in frames]
    assert names == [
        "test_the_crash_frames_come_in_order_with_the_outermost_first",
        "raise_from_tq_file",
        "failing",
    ]


def levels_deep(depth: int) -> None:
    """Raise after ``depth`` further calls."""
    if depth == 0:
        raise RuntimeError("deep")
    levels_deep(depth - 1)


def crash_frames(depth: int, settings: Settings = SETTINGS) -> list[str]:
    """The traceback strings of a crash raised ``depth`` calls deep."""
    try:
        levels_deep(depth)
    except RuntimeError as crash:
        frames: list[str] = line_of(crash, settings=settings)["error"]["traceback"]
        return frames
    raise AssertionError("no crash")


def test_a_deep_crash_keeps_the_thirty_innermost_frames() -> None:
    frames = crash_frames(40)
    assert len(frames) == 30
    assert frames[-1].endswith(" in levels_deep")
    assert not any(frame.endswith(" in crash_frames") for frame in frames)


def test_a_crash_of_exactly_the_cap_is_kept_whole() -> None:
    # crash_frames + 29 levels = 30 frames: boundary guard of the cap
    frames = crash_frames(28)
    assert len(frames) == 30
    assert frames[0].endswith(" in crash_frames")


def test_the_cap_is_the_setting_and_not_a_constant() -> None:
    frames = crash_frames(10, replace(SETTINGS, trace_frames=3))
    assert len(frames) == 3
    assert frames[-1].endswith(" in levels_deep")
