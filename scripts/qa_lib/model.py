"""The parts of a parsed QA scenario: its commands, its setup and what is pending."""

from __future__ import annotations

from dataclasses import dataclass, field


class ScenarioError(ValueError):
    """A scenario file is malformed; the message says where."""


@dataclass
class Command:
    """One ``tq`` command of a scenario and what it is expected to print."""

    text: str
    line: int
    stdin: str | None = None
    parallel: bool = False
    stdout_closed: bool = False
    expected_out: list[str] = field(default_factory=list)
    expected_err: list[str] = field(default_factory=list)
    exit_code: int | None = 0
    env: dict[str, str] = field(default_factory=dict)  # @env settings in force for it
    lock_seconds: float | None = None  # @lock N
    keep_wal: bool = False  # @keep-wal
    signal: str | None = None  # @signal NAME N: one of the names in directives.SIGNALS
    signal_after: float = 0.0  # ... and N
    tty: bool = False  # @tty: standard input is a terminal
    clock_offset: int = 0  # seconds of @advance in force: the fake clock runs this far ahead
    clock_at: int | None = None  # @clock: the pinned instant, Unix seconds (ADR-43)
    expected_toast: list[str] = field(default_factory=list)  # ~ lines


@dataclass
class Scenario:
    """A scenario: identity, tags, setup and commands."""

    id: str
    title: str
    tags: list[str]
    source: str
    line: int
    meta: dict[str, str] = field(default_factory=dict)
    env: dict[str, str] = field(default_factory=dict)  # only the settings before the first command
    db: str | None = None
    readonly: bool = False
    data_under_mnt: bool = False
    db_tasks: int = 0  # N of @db tasks N
    noenter: bool = False
    data_link_to_mnt: bool = False
    fake_powershell: str | None = None  # "ok" or "fail"
    known: str | None = None
    commands: list[Command] = field(default_factory=list)


@dataclass
class Pending:
    """What is in force for the next command(s) of the scenario being read."""

    parallel: int = 0
    stdin: str | None = None
    stdout_closed: bool = False
    lock_seconds: float | None = None
    keep_wal: bool = False
    signal: str | None = None
    signal_after: float = 0.0
    tty: bool = False
    clock_offset: int = 0  # the sum of @advance since the last @clock; lasts until the heading
    clock_at: int | None = None  # the instant of the last @clock; lasts until the next heading
    env: dict[str, str] = field(default_factory=dict)  # lasts until the next heading
