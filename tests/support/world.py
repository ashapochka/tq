"""Shared state and helpers for the behavior (Gherkin) tests.

A ``World`` is created fresh for each scenario. It holds the fake clock, the
captured result of the last command, and helpers to read what was stored.
"""

import contextlib
import io
import shlex
import sqlite3
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import pytest

DEFAULT_WALL_CLOCK = datetime(2026, 11, 24, 8, 0)  # a Tuesday, local wall time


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

    @property
    def now(self) -> datetime:
        """The injected current time: a fixed moment, or the wall clock in the local time zone."""
        if self.fixed_now is not None:
            return self.fixed_now
        return self.wall_clock.astimezone()

    @property
    def db_path(self) -> Path:
        """Where the task database is expected to be."""
        return self.data_home / "tq" / "tq.db"

    def run(self, argv: list[str], stdin_text: str = "") -> int:
        """Run ``cli.main`` in-process and record its exit code and output."""
        from tq import cli  # imported late so a missing implementation fails the step

        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(argv, io.StringIO(stdin_text), self.now)
        self.exit_code, self.stdout, self.stderr = code, out.getvalue(), err.getvalue()
        self.exit_codes.append(code)
        self.outputs.append(self.stdout)
        return code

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
