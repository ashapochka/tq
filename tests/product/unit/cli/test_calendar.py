"""The terminal helpers of ``tq.cli.calendar`` (ADR-49 rule 3e)."""

import io
import termios
from datetime import UTC, datetime

import pytest

from support.configuration import configured_settings
from tq.cli.calendar import (
    _WaitPrompt,
    calendar_command,
    flush_terminal,
    read_pasted_line,
    terminal_descriptor,
)
from tq.domain.calendar_client import ConnectOutcome
from tq.domain.calendar_errors import CalendarError, NoClientError, SignInTimeoutError

NOW = datetime(2026, 12, 14, tzinfo=UTC)


class _Terminal(io.StringIO):
    """A stream that says it is a terminal and has a descriptor."""

    def isatty(self) -> bool:
        return True

    def fileno(self) -> int:
        return 7


class _Piped(io.StringIO):
    """A stream that is not a terminal but has a descriptor."""

    def fileno(self) -> int:
        return 8


def test_a_stream_without_a_descriptor_has_none() -> None:
    """Covers cli/calendar.py:79-80. Rules out an error escaping for in-memory input."""
    assert terminal_descriptor(io.StringIO()) is None


def test_a_stream_with_a_descriptor_gives_it() -> None:
    """Rules out a ``None`` for a real stream."""
    assert terminal_descriptor(_Terminal()) == 7


def test_a_terminal_is_flushed_of_unread_input(monkeypatch: pytest.MonkeyPatch) -> None:
    """Covers cli/calendar.py:86. Rules out a late paste left for the shell."""
    calls: list[tuple[int, int]] = []
    monkeypatch.setattr(termios, "tcflush", lambda fd, queue: calls.append((fd, queue)))
    flush_terminal(_Terminal())
    assert calls == [(7, termios.TCIFLUSH)]


def test_a_stream_that_is_not_a_terminal_is_not_flushed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Rules out flushing a pipe."""
    calls: list[tuple[int, int]] = []
    monkeypatch.setattr(termios, "tcflush", lambda fd, queue: calls.append((fd, queue)))
    flush_terminal(_Piped())
    assert calls == []


class _FakeConnection:
    """A connection that finishes, or refuses, as told."""

    def __init__(self, refusal: CalendarError | None) -> None:
        self._refusal = refusal

    def connect(self, *_args: object) -> ConnectOutcome:
        if self._refusal is not None:
            raise self._refusal
        return ConnectOutcome(reconnected=False, calendar_created=True)


def test_connect_flushes_the_terminal_once_after_a_success(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rules out a late paste reaching the shell after a connect (F-04)."""
    calls: list[tuple[int, int]] = []
    monkeypatch.setattr(termios, "tcflush", lambda fd, queue: calls.append((fd, queue)))
    monkeypatch.setattr(
        "tq.service.calendar_connect.calendar_connection",
        lambda settings: _FakeConnection(None),
    )
    calendar_command(["connect"], _Terminal(), NOW, configured_settings())
    assert calls == [(7, termios.TCIFLUSH)]


def test_connect_flushes_the_terminal_once_after_a_refusal(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rules out a refusal swallowed (the test must see it raised) or an unflushed paste (F-02)."""
    calls: list[tuple[int, int]] = []
    monkeypatch.setattr(termios, "tcflush", lambda fd, queue: calls.append((fd, queue)))
    monkeypatch.setattr(
        "tq.service.calendar_connect.calendar_connection",
        lambda settings: _FakeConnection(NoClientError("tq has no Google client yet.")),
    )
    with pytest.raises(NoClientError):
        calendar_command(["connect"], _Terminal(), NOW, configured_settings())
    assert calls == [(7, termios.TCIFLUSH)]


def test_a_timed_out_connect_raises_its_own_class_with_the_hint_sentence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """C1: rules out a wrapper class (the trace's ``kind``), or a chained cause shown."""
    monkeypatch.setattr(termios, "tcflush", lambda fd, queue: None)
    refusal = SignInTimeoutError(
        "No sign-in arrived within 5 minutes, so tq is not connected.", "again"
    )
    monkeypatch.setattr(
        "tq.service.calendar_connect.calendar_connection",
        lambda settings: _FakeConnection(refusal),
    )
    with pytest.raises(SignInTimeoutError) as caught:
        calendar_command(["connect"], _Terminal(), NOW, configured_settings())
    assert str(caught.value) == (
        "No sign-in arrived within 5 minutes, so tq is not connected. "
        "Run tq calendar connect again."
    )
    assert caught.value.__cause__ is None
    assert caught.value.__suppress_context__


def test_the_disconnect_help_describes_ending_the_sign_in(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """C8: rules out the old lower-case description."""
    with pytest.raises(SystemExit):
        calendar_command(["disconnect", "--help"], io.StringIO(), NOW, configured_settings())
    assert "End the sign-in to Google; tq keeps the client." in capsys.readouterr().out


def test_the_calendar_help_lists_disconnect_as_ending_the_sign_in(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """C8: rules out the old ``revoke`` wording in the command list."""
    assert calendar_command(["--help"], io.StringIO(), NOW, configured_settings()) == 0
    assert "  disconnect                    end the sign-in; tq keeps the client" in (
        capsys.readouterr().out
    )


def test_a_line_longer_than_the_limit_gives_its_first_part_and_drops_the_rest() -> None:
    """Rules out an unbounded read, and the rest of the line asked for as a second line (F-05)."""
    stdin = io.StringIO("abcdefghij\nnext\n")
    assert read_pasted_line(stdin, 4) == "abcd"
    assert read_pasted_line(stdin, 8) == "next\n"
    assert read_pasted_line(stdin, 8) is None


def test_the_end_of_input_gives_none() -> None:
    """Rules out an empty string standing for the end."""
    assert read_pasted_line(io.StringIO(""), 4) is None


def test_a_line_that_fits_is_given_whole_with_its_line_end() -> None:
    """Rules out cutting a line that is within the limit."""
    assert read_pasted_line(io.StringIO("abc\n"), 4) == "abc\n"


def _stderr_after_a_line(stream: io.StringIO, capsys: pytest.CaptureFixture[str]) -> str:
    prompt = _WaitPrompt(stream, configured_settings())
    prompt.show_link("https://example.test/link")
    capsys.readouterr()
    prompt.read()
    prompt.close()
    return capsys.readouterr().err


def test_a_line_typed_at_a_terminal_leaves_the_prompt_closed(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Covers cli/calendar.py:108. Rules out an extra line end after the echo's."""
    assert _stderr_after_a_line(_Terminal("http://x\n"), capsys) == ""


def test_a_line_from_a_pipe_still_gets_the_prompts_line_end(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Rules out dropping the line end when no echo supplied one."""
    assert _stderr_after_a_line(_Piped("http://x\n"), capsys) == "\n"
