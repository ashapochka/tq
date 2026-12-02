"""Shared state and helpers for the behavior (Gherkin) tests.

A ``World`` is created fresh for each scenario. It holds the fake clock, the
captured result of the last command, and helpers to read what was stored.
"""

import contextlib
import io
import shlex
import sqlite3
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import TextIO
from unittest import mock

import pytest

from support.configuration import configured_settings
from tq.domain.settings import Settings

DEFAULT_WALL_CLOCK = datetime(2026, 11, 24, 8, 0)  # a Tuesday, local wall time


class TerminalInput(io.StringIO):
    """Standard input that is a terminal: ``isatty()`` is true and an answer is echoed.

    Reading an answer first runs ``before_answer`` (another command in another terminal), then
    prints the line break the user's Enter key would print. ``at_end`` is the end of input
    (Ctrl-D): no echo. ``interrupt`` is Ctrl-C at the question.
    """

    def __init__(
        self,
        answer: str = "",
        *,
        at_end: bool = False,
        interrupt: bool = False,
        before_answer: Callable[[], None] | None = None,
        no_line_end: bool = False,
        echo: bool = True,
    ) -> None:
        super().__init__("")
        self._answer, self._at_end, self._interrupt = answer, at_end, interrupt
        self._echo = echo  # false: a terminal whose echo is not the program's standard error
        self._no_line_end = no_line_end  # the answer is typed, then the input ends (Ctrl-D)
        self._before_answer = before_answer

    def isatty(self) -> bool:
        return True

    def readline(self, size: int = -1, /) -> str:
        if self._before_answer is not None:
            self._before_answer()
        if self._interrupt:
            raise KeyboardInterrupt
        if self._at_end:
            return ""
        if self._no_line_end:
            return self._answer  # no Enter key, so no echo
        if self._echo:
            print(file=sys.stderr)  # the terminal echoes the Enter key, next to the prompt
        return self._answer + "\n"


@dataclass
class World:
    """Everything one scenario needs: where data lives, the clock and the last result."""

    data_home: Path
    wall_clock: datetime = DEFAULT_WALL_CLOCK
    exit_code: int | None = None
    stdout: str = ""
    stderr: str = ""
    exit_codes: list[int] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)  # stdout of every command run, in order
    tasks_before: list[dict[str, object]] = field(default_factory=list)  # snapshot for 'unchanged'
    waiting_input: str = ""  # what standard input holds for a command that reads a line
    long_id: str = ""  # the task ID of thousands of digits that the last command was given

    fixed_now: datetime | None = None  # a moment given in UTC, whatever the local time zone is
    settings: Settings = field(default_factory=configured_settings)  # a step may shorten a timeout
    through_entry_point: bool = False  # run ``cli.run`` (which reads the configuration file)
    configuration_file: Path | None = None  # the damaged file of a configuration scenario

    @property
    def now(self) -> datetime:
        """The injected current time: a fixed moment, or the wall clock in the local time zone."""
        if self.fixed_now is not None:
            return self.fixed_now
        return self.wall_clock.astimezone()

    @property
    def db_path(self) -> Path:
        """Where the task database is expected to be."""
        return self.data_home / self.settings.data_directory / self.settings.database_file

    def run(self, argv: list[str], stdin_text: str = "", stdin: TextIO | None = None) -> int:
        """Run ``cli.main`` in-process and record its exit code and output.

        Standard input is ``stdin`` when given, otherwise a plain stream holding ``stdin_text``.
        """
        from tq import cli  # imported late so a missing implementation fails the step

        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            if self.through_entry_point:
                code = self._run_entry_point(argv)
            else:
                source = stdin if stdin is not None else io.StringIO(stdin_text)
                code = cli.main(argv, source, self.now, self.settings)
        self.exit_code, self.stdout, self.stderr = code, out.getvalue(), err.getvalue()
        self.exit_codes.append(code)
        self.outputs.append(self.stdout)
        return code

    def run_aside(self, command_line: str) -> None:
        """Run a command in 'another terminal': it does not become the last result."""
        from tq import cli

        words = shlex.split(command_line)
        assert words[0] == "tq", f"scenario command must start with tq: {command_line}"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = cli.main(words[1:], io.StringIO(""), self.now, self.settings)
        assert code == 0, f"the command in the other terminal failed: {command_line}"

    def _run_entry_point(self, argv: list[str]) -> int:
        """Run ``cli.run``, the installed command's entry point, and return its exit status."""
        from tq import cli

        status: object = None
        with mock.patch.object(sys, "argv", ["tq", *argv]):
            try:
                cli.run()
            except SystemExit as stop:
                status = stop.code
        if not isinstance(status, int):
            raise AssertionError(f"cli.run should exit with a status, not {status!r}")
        return status

    def run_command_line(self, command_line: str, stdin_text: str = "") -> int:
        """Run a command typed as in a shell, such as ``tq add "a b"``."""
        words = shlex.split(command_line)
        assert words[0] == "tq", f"scenario command must start with tq: {command_line}"
        return self.run(words[1:], stdin_text)

    def tasks(self) -> list[dict[str, object]]:
        """Read every stored task straight from the database file, oldest first."""
        if not self.db_path.exists():
            return []
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        try:
            rows = connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
        finally:
            connection.close()
        return [dict(row) for row in rows]


def set_time_zone(monkeypatch: pytest.MonkeyPatch, zone: str) -> None:
    """Set the process time zone (``TZ``) and make the C library notice."""
    monkeypatch.setenv("TZ", zone)
    time.tzset()
