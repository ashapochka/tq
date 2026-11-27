"""Tests of how the process ends: normally, and when the reader of its output is gone."""

import contextlib
import io
import os
import sys

import pytest

from support.configuration import configured_settings
from tq.cli import exits

PROGRAM = configured_settings().command


def pipe_without_reader() -> io.TextIOWrapper:
    """A text stream on a real pipe whose reading end is already closed."""
    read_end, write_end = os.pipe()
    os.close(read_end)
    return io.TextIOWrapper(io.FileIO(write_end, "w"), encoding="utf-8")


def close_quietly(stream: io.TextIOWrapper) -> None:
    # The buffer may still hold text for the closed pipe; that is the point.
    with contextlib.suppress(OSError):
        stream.close()


def test_finish_returns_the_command_code_when_output_is_fine() -> None:
    stream = io.StringIO()
    assert exits.finish(lambda: 3, stream, PROGRAM) == 3


def test_a_closed_pipe_at_the_final_flush_ends_with_141(capsys: pytest.CaptureFixture[str]) -> None:
    stream = pipe_without_reader()

    def command() -> int:
        stream.write("line\n")  # buffered: the failure comes at the flush
        return 0

    try:
        assert exits.finish(command, stream, PROGRAM) == exits.EXIT_CLOSED_PIPE == 141
    finally:
        close_quietly(stream)
    assert capsys.readouterr().err == ""


def test_a_closed_pipe_while_printing_ends_with_141() -> None:
    stream = pipe_without_reader()

    def command() -> int:
        stream.write("x" * 100_000)
        stream.flush()
        return 0

    try:
        assert exits.finish(command, stream, PROGRAM) == 141
    finally:
        close_quietly(stream)


def test_after_a_closed_pipe_further_writes_go_nowhere() -> None:
    stream = pipe_without_reader()
    try:
        stream.write("a\n")
        exits.finish(lambda: 0, stream, PROGRAM)
        stream.write("more\n")
        stream.flush()  # would raise BrokenPipeError if the descriptor still led to the pipe
    finally:
        close_quietly(stream)


def test_run_routes_the_real_command_through_finish(monkeypatch: pytest.MonkeyPatch) -> None:
    from tq import cli

    seen: list[object] = []
    monkeypatch.setattr(sys, "argv", ["tq", "when", "tomorrow"])
    monkeypatch.setattr(
        cli.exits,
        "finish",
        lambda command, stdout, program: seen.append((stdout, program)) or 7,
    )
    with pytest.raises(SystemExit) as raised:
        cli.run()
    assert raised.value.code == 7
    assert seen == [(sys.stdout, configured_settings().command)]


def test_a_closed_pipe_on_a_stream_without_a_descriptor_still_ends_with_141() -> None:
    class GoneReader(io.StringIO):
        def flush(self) -> None:
            raise BrokenPipeError

    assert exits.finish(lambda: 0, GoneReader(), PROGRAM) == 141


def test_output_that_cannot_be_written_is_one_line_and_status_1(
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FullDisk(io.StringIO):
        def flush(self) -> None:
            raise OSError(28, "No space left on device")

    assert exits.finish(lambda: 0, FullDisk(), "tqx") == 1
    assert capsys.readouterr().err == "tqx: cannot write the output: No space left on device\n"
