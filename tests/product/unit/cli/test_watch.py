"""``run_watch`` with a fake clock and sleep, and the exact texts of ``tq watch`` (design D5)."""

import io
import json
import sqlite3
import sys
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from support.configuration import configured_settings
from support.fake_powershell import install_fake_powershell, shown_notifications
from tq.cli.watch import (
    format_reminder,
    format_toast_failure,
    format_toast_line,
    format_toast_title,
    format_watch_start,
    run_watch,
    watch_command,
    watch_parser,
)
from tq.domain.command_summary import CommandSummary
from tq.domain.errors import TqError
from tq.domain.priority import Priority
from tq.domain.settings import Settings
from tq.domain.task import Task
from tq.service.reminders import claim_reminders
from tq.service.tracing import Tracer
from tq.storage.environment import Environment
from tq.storage.paths import DataDirectoryError, database_location
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 24, 10, 0, tzinfo=UTC)  # a Tuesday
CREATED = NOW - timedelta(days=1)
START_LINE = "Watching for due tasks every 30 seconds. Press Ctrl-C to stop."


class FakeTime:
    """A clock that starts at ``NOW`` and a sleep that moves it, then raises Ctrl-C.

    ``actions`` maps the number of a sleep (1 is the first) to something done during it.
    """

    def __init__(
        self, stop_after: int = 1, actions: dict[int, Callable[[], None]] | None = None
    ) -> None:
        self.now = NOW
        self.asked: list[float] = []
        self._stop_after = stop_after
        self._actions = actions or {}

    def clock(self) -> datetime:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.asked.append(seconds)
        self.now += timedelta(seconds=seconds)
        action = self._actions.get(len(self.asked))
        if action is not None:
            action()
        if len(self.asked) >= self._stop_after:
            raise KeyboardInterrupt


def never_sleep(seconds: float) -> None:
    raise AssertionError(f"slept {seconds} seconds")


def store_tasks(*tasks: tuple[str, datetime | None]) -> None:
    """Create the user's database and add each ``(title, due)``, created a day ago."""
    path = database_location(Environment.of_this_process(), SETTINGS)
    path.parent.mkdir(parents=True, exist_ok=True)
    store = TaskStore(path, SETTINGS)
    for title, due in tasks:
        store.add(title, due, CREATED)
    store.close()


def watch(argv: list[str], fake: FakeTime, settings: Settings = SETTINGS) -> int:
    return run_watch(argv, NOW, settings, fake.clock, fake.sleep)


def lines(text: str) -> list[str]:
    return text.splitlines()


# --- the loop ---------------------------------------------------------------------


def test_watch_prints_the_start_line_on_standard_error_and_asks_for_the_interval(
    data_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    fake = FakeTime(stop_after=1)
    assert watch([], fake) == 0
    captured = capsys.readouterr()
    assert captured.err == START_LINE + "\n\n"  # the start line, then Ctrl-C's empty line
    assert captured.out == ""
    assert fake.asked == [SETTINGS.watch_interval_seconds]


def test_watch_opens_the_database_at_start_like_every_command(
    data_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    watch([], FakeTime())
    assert database_location(Environment.of_this_process(), SETTINGS).exists()


def test_watch_checks_at_start_and_after_every_sleep_with_the_clock(
    data_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store_tasks(("first", NOW), ("second", NOW + timedelta(seconds=20)))
    fake = FakeTime(stop_after=2)
    assert watch([], fake) == 0
    assert lines(capsys.readouterr().out) == [
        "due #1  first  (Tue 24 Nov 10:00)",
        "due #2  second  (Tue 24 Nov 10:00)",
    ]
    assert fake.asked == [SETTINGS.watch_interval_seconds] * 2


def tracer_to(target: Path) -> Tracer:
    """A tracer that writes ``watch``'s lines to ``target``, started at ``NOW``."""
    environment = Environment({SETTINGS.trace_variable: str(target)})
    return Tracer.for_environment(environment, CommandSummary("watch", (), (), 0), NOW, SETTINGS)


def exit_ts(target: Path) -> object:
    lines_written = [json.loads(line) for line in target.read_text(encoding="utf-8").splitlines()]
    (exit_line,) = [line for line in lines_written if line["event"] == "exit"]
    return exit_line["ts"]


def test_ctrl_c_gives_the_exit_line_the_time_of_the_stop(data_home: Path, tmp_path: Path) -> None:
    """Rules out: an exit line that carries the start time after Ctrl-C."""
    target = tmp_path / "watch.jsonl"
    tracer = tracer_to(target)
    fake = FakeTime(stop_after=1)
    assert run_watch([], NOW, SETTINGS, fake.clock, fake.sleep, tracer) == 0
    tracer.finish(0)
    assert fake.now - NOW == timedelta(seconds=SETTINGS.watch_interval_seconds)
    assert exit_ts(target) == fake.now.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def test_the_end_of_once_gives_the_exit_line_the_time_of_the_stop(
    data_home: Path, tmp_path: Path
) -> None:
    """Rules out: an exit line that carries the start time after ``--once``."""
    target = tmp_path / "once.jsonl"
    tracer = tracer_to(target)
    stopped = NOW + timedelta(seconds=1)
    assert run_watch(["--once"], NOW, SETTINGS, lambda: stopped, never_sleep, tracer) == 0
    tracer.finish(0)
    assert exit_ts(target) == "2026-11-24T10:00:01.000Z"


def test_an_error_that_is_not_busy_gives_the_exit_line_the_time_of_the_failed_check(
    data_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rules out: an exit line that carries the start time when the second check fails."""
    target = tmp_path / "failed.jsonl"
    tracer = tracer_to(target)

    def move_data_under_mnt() -> None:
        monkeypatch.setenv("XDG_DATA_HOME", "/mnt/tq-test-nonexistent")

    fake = FakeTime(stop_after=5, actions={1: move_data_under_mnt})
    with pytest.raises(DataDirectoryError):
        run_watch([], NOW, SETTINGS, fake.clock, fake.sleep, tracer)
    tracer.finish(1)
    assert fake.now > NOW
    assert exit_ts(target) == fake.now.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def test_a_toast_failure_line_comes_before_the_warning_of_a_trace_that_cannot_be_written(
    data_home: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Rules out: the trace warning printed before the toast failure of the same check."""
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    store_tasks(("call mom", NOW))
    missing = tmp_path / "missing" / "trace.jsonl"
    tracer = tracer_to(missing)
    assert run_watch(["--once", "--toast"], NOW, SETTINGS, lambda: NOW, never_sleep, tracer) == 0
    assert lines(capsys.readouterr().err) == [
        "tq watch: could not show a Windows notification (powershell.exe was not found); "
        "reminders still print here.",
        f"{SETTINGS.command}: warning: cannot write the trace file '{missing}': "
        "no such file or directory; the command itself is not affected.",
    ]


def test_ctrl_c_during_the_sleep_ends_with_status_0_and_one_empty_line(
    data_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    fake = FakeTime(stop_after=3)
    assert watch([], fake) == 0
    assert capsys.readouterr().err == START_LINE + "\n\n"
    assert len(fake.asked) == 3


def test_ctrl_c_during_a_check_ends_with_status_0_and_one_empty_line(
    data_home: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    store_tasks(("call mom", NOW))

    class ReaderPressesCtrlC(io.StringIO):
        def write(self, text: str, /) -> int:
            raise KeyboardInterrupt

    monkeypatch.setattr(sys, "stdout", ReaderPressesCtrlC())
    assert watch([], FakeTime(), SETTINGS) == 0
    assert capsys.readouterr().err == START_LINE + "\n\n"
    assert claim_reminders(SETTINGS, NOW) == []  # the claim was committed before the line


def test_ctrl_c_during_the_start_up_open_ends_with_status_0_and_one_empty_line(
    data_home: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def interrupted(settings: Settings) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr("tq.cli.watch.open_task_service", interrupted)
    assert watch([], FakeTime()) == 0
    assert capsys.readouterr().err == "\n"


def test_a_busy_check_is_skipped_without_a_message_and_the_next_one_reminds(
    data_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store_tasks(("call mom", NOW + timedelta(seconds=10)))
    path = database_location(Environment.of_this_process(), SETTINGS)
    held: list[sqlite3.Connection] = []

    def take_lock() -> None:
        lock = sqlite3.connect(path, isolation_level=None)
        lock.execute("BEGIN IMMEDIATE")
        held.append(lock)

    def release_lock() -> None:
        held[0].execute("ROLLBACK")
        held[0].close()

    fake = FakeTime(stop_after=3, actions={1: take_lock, 2: release_lock})
    assert watch([], fake) == 0
    captured = capsys.readouterr()
    assert captured.out == "due #1  call mom  (Tue 24 Nov 10:00)\n"
    assert captured.err == START_LINE + "\n\n"


def test_an_error_that_is_not_busy_passes_up_to_the_command(
    data_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def move_data_under_mnt() -> None:
        monkeypatch.setenv("XDG_DATA_HOME", "/mnt/tq-test-nonexistent")

    fake = FakeTime(stop_after=5, actions={1: move_data_under_mnt})
    with pytest.raises(DataDirectoryError):
        watch([], fake)
    assert len(fake.asked) == 1


def test_a_database_watch_cannot_use_stops_it_at_start(data_home: Path) -> None:
    path = database_location(Environment.of_this_process(), SETTINGS)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"These are my notes, not a database.\n")
    with pytest.raises(TqError):
        watch([], FakeTime())
    assert path.read_bytes() == b"These are my notes, not a database.\n"


# --- the notification ---------------------------------------------------------------


def use_powershell(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, exit_status: int = 0) -> Path:
    """Put only the fake ``powershell.exe`` on ``PATH``; return its log."""
    log = tmp_path / "toasts.jsonl"
    install_fake_powershell(tmp_path / "fake-bin", log, exit_status)
    monkeypatch.setenv("PATH", str(tmp_path / "fake-bin"))
    return log


def test_toast_shows_one_notification_for_a_check_in_the_order_of_the_lines(
    data_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log = use_powershell(tmp_path, monkeypatch)
    store_tasks(("call mom", NOW - timedelta(hours=1)), ("pay rent", NOW - timedelta(hours=2)))
    assert watch(["--once", "--toast"], FakeTime(), SETTINGS) == 0
    assert shown_notifications(log) == [("tq: 2 tasks due", ["#2  pay rent", "#1  call mom"])]


def test_without_toast_no_notification_is_shown(
    data_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log = use_powershell(tmp_path, monkeypatch)
    store_tasks(("call mom", NOW - timedelta(hours=1)))
    assert watch(["--once"], FakeTime(), SETTINGS) == 0
    assert not log.exists()


def test_toast_with_nothing_due_shows_nothing(
    data_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log = use_powershell(tmp_path, monkeypatch)
    store_tasks(("call mom", NOW + timedelta(hours=1)))
    assert watch(["--once", "--toast"], FakeTime(), SETTINGS) == 0
    assert not log.exists()


def test_the_notification_title_names_the_configured_program(
    data_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log = use_powershell(tmp_path, monkeypatch)
    store_tasks(("call mom", NOW - timedelta(hours=1)))
    settings = replace(SETTINGS, command="zz")
    assert watch(["--once", "--toast"], FakeTime(), settings) == 0
    assert shown_notifications(log) == [("zz: 1 task due", ["#1  call mom"])]


def test_the_notification_failure_is_printed_once_in_a_run_and_the_lines_go_on(
    data_home: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    store_tasks(("first", NOW), ("second", NOW + timedelta(seconds=10)))
    assert watch(["--toast"], FakeTime(stop_after=2), SETTINGS) == 0
    captured = capsys.readouterr()
    failure = (
        "tq watch: could not show a Windows notification (powershell.exe was not found); "
        "reminders still print here."
    )
    assert lines(captured.err) == [START_LINE, failure, ""]
    assert lines(captured.out) == [
        "due #1  first  (Tue 24 Nov 10:00)",
        "due #2  second  (Tue 24 Nov 10:00)",
    ]


def test_a_quick_check_prints_the_failure_each_time_it_runs(
    data_home: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    use_powershell(tmp_path, monkeypatch, exit_status=1)
    store_tasks(("call mom", NOW - timedelta(hours=1)))
    assert watch(["--once", "--toast"], FakeTime(), SETTINGS) == 0
    assert capsys.readouterr().err == (
        "tq watch: could not show a Windows notification (powershell.exe ended with "
        "status 1); reminders still print here.\n"
    )


# --- --once ---------------------------------------------------------------------


def test_once_makes_one_check_and_makes_no_start_up_open(
    data_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_watch(["--once"], NOW, SETTINGS, FakeTime().clock, never_sleep) == 0
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "")
    assert not data_home.exists()


def test_once_prints_the_due_tasks_at_the_given_moment_and_returns_without_sleeping(
    data_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store_tasks(("call mom", NOW), ("later", NOW + timedelta(seconds=1)))
    assert run_watch(["--once"], NOW, SETTINGS, FakeTime().clock, never_sleep) == 0
    assert capsys.readouterr().out == "due #1  call mom  (Tue 24 Nov 10:00)\n"


def test_the_registered_command_runs_a_quick_check(
    data_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store_tasks(("call mom", NOW))
    assert watch_command(["--once"], io.StringIO(""), NOW, SETTINGS) == 0
    assert capsys.readouterr().out == "due #1  call mom  (Tue 24 Nov 10:00)\n"


# --- the parser ------------------------------------------------------------------


def test_the_parser_takes_the_two_options_in_any_order_and_nothing_else() -> None:
    parser = watch_parser("tq")
    assert parser.prog == "tq watch"
    both = parser.parse_args(["--toast", "--once"])
    assert (both.once, both.toast) == (True, True)
    neither = parser.parse_args([])
    assert (neither.once, neither.toast) == (False, False)
    with pytest.raises(SystemExit) as stop:
        parser.parse_args(["3"])
    assert stop.value.code == 2


def test_the_parser_names_its_description_and_options() -> None:
    text = " ".join(watch_parser("tq").format_help().split())
    assert (
        "Remind you of each task once, when its due time comes: checking until Ctrl-C, "
        "or once with --once."
    ) in text
    assert "--once check once and exit; for a shell prompt" in text
    assert "--toast also show a Windows notification (from WSL)" in text


def test_the_parser_uses_the_program_name_it_is_given() -> None:
    assert watch_parser("zz").prog == "zz watch"


# --- the texts --------------------------------------------------------------------


def task(priority: Priority = Priority.MEDIUM, due: datetime | None = NOW) -> Task:
    return Task(id=7, title="call mom", due=due, created=CREATED, priority=priority)


def test_a_reminder_names_the_task_and_its_due_time() -> None:
    assert format_reminder(task(), NOW) == "due #7  call mom  (Tue 24 Nov 10:00)"


def test_a_reminder_shows_a_priority_that_is_not_medium() -> None:
    assert (
        format_reminder(task(Priority.HIGH), NOW) == "due #7  call mom  [high]  (Tue 24 Nov 10:00)"
    )
    assert format_reminder(task(Priority.LOW), NOW) == "due #7  call mom  [low]  (Tue 24 Nov 10:00)"


def test_a_reminder_writes_the_year_when_it_is_not_this_year() -> None:
    due = datetime(2027, 1, 5, 9, 30, tzinfo=UTC)
    assert format_reminder(task(due=due), NOW) == "due #7  call mom  (Tue 5 Jan 2027 09:30)"


def test_a_reminder_does_not_carry_the_overdue_mark() -> None:
    assert "overdue" not in format_reminder(task(due=NOW - timedelta(days=3)), NOW)


def test_the_notification_title_counts_the_tasks() -> None:
    assert format_toast_title("tq", 1) == "tq: 1 task due"
    assert format_toast_title("tq", 2) == "tq: 2 tasks due"
    assert format_toast_title("zz", 12) == "zz: 12 tasks due"


def test_a_notification_line_is_the_id_and_the_title() -> None:
    assert format_toast_line(task()) == "#7  call mom"


def test_the_notification_failure_names_the_program_and_the_reason() -> None:
    assert format_toast_failure("tq", "powershell.exe was not found") == (
        "tq watch: could not show a Windows notification (powershell.exe was not found); "
        "reminders still print here."
    )
    assert format_toast_failure("zz", "r").startswith("zz watch: ")


def test_the_start_line_names_the_interval() -> None:
    assert format_watch_start(30) == START_LINE
    assert format_watch_start(0.5) == (
        "Watching for due tasks every 0.5 seconds. Press Ctrl-C to stop."
    )
