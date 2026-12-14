"""Tests of the trace helpers the commands share: the warning line and ``watch``'s trace calls."""

import io
import sys
from datetime import UTC, datetime

import pytest

from support.configuration import configured_settings
from tq.cli import trace_output
from tq.domain.errors import TqError

PROGRAM = configured_settings().command
AT = datetime(2026, 12, 14, 10, 0, tzinfo=UTC)


def test_no_trace_warning_prints_nothing(capsys: pytest.CaptureFixture[str]) -> None:
    """Rules out: a line for ``None``."""
    trace_output.print_trace_warning(PROGRAM, None)
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "")


def test_a_trace_warning_is_one_line_with_the_program_and_the_word_warning(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Rules out: a line without ``warning:``, or one that repeats the old prefix."""
    trace_output.print_trace_warning("tqx", "cannot write the trace file 'a': b.")
    assert capsys.readouterr().err == "tqx: warning: cannot write the trace file 'a': b.\n"


def test_a_trace_warning_flushes_standard_output_before_it_prints_on_standard_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rules out: a warning printed before the flush of the command's own output."""
    events: list[str] = []

    class Recorder(io.StringIO):
        def flush(self) -> None:
            events.append("flush")

        def write(self, text: str, /) -> int:
            events.append(text)
            return len(text)

    one_stream = Recorder()
    monkeypatch.setattr(sys, "stdout", one_stream)
    monkeypatch.setattr(sys, "stderr", one_stream)
    trace_output.print_trace_warning(PROGRAM, "Cannot write the trace file.")
    assert events[0] == "flush"
    assert "".join(events[1:]) == f"{PROGRAM}: warning: Cannot write the trace file.\n"


def test_a_closed_output_pipe_does_not_stop_the_trace_warning(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Rules out: a BrokenPipeError from the flush that escapes and hides the warning."""

    class GoneReader(io.StringIO):
        def flush(self) -> None:
            raise BrokenPipeError

    monkeypatch.setattr(sys, "stdout", GoneReader())
    trace_output.print_trace_warning(PROGRAM, "w")
    assert capsys.readouterr().err == f"{PROGRAM}: warning: w\n"


def test_trace_start_without_a_tracer_does_nothing(capsys: pytest.CaptureFixture[str]) -> None:
    """Coverage: `trace_start` no-op branch; rules out a crash on ``None``."""
    trace_output.trace_start(None, PROGRAM, AT)
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "")


def test_trace_stop_without_a_tracer_does_nothing() -> None:
    """Coverage: `trace_stop` no-op branch; rules out a crash on ``None``."""
    trace_output.trace_stop(None, AT)


def test_trace_failed_check_without_a_tracer_does_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Coverage: `trace_failed_check` no-op branch; rules out a crash on ``None``."""
    trace_output.trace_failed_check(None, PROGRAM, AT, TqError("busy"))
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "")
