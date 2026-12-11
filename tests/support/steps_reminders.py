"""Gherkin steps for task reminders: ``tq watch`` with a fake clock, locks and toasts.

The ``tq watch ... for N minutes`` steps call ``run_watch`` in-process with a fake clock and a
fake sleep: the sleep moves the clock, runs the steps scheduled for the moments it passes
(another terminal, a write lock taken or released) and raises ``KeyboardInterrupt`` once the
asked duration has passed. ``--once`` scenarios go through ``cli.main``. No step may start the
real ``powershell.exe``: every notification step puts only the fake one (or nothing) on ``PATH``.
"""

import contextlib
import io
import os
import shlex
import sqlite3
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, then, when

from support.fake_powershell import install_fake_powershell, shown_notifications
from support.steps_failures import Surroundings, _read_one_line_then_close, _run_into_pipe
from support.world import World
from tq.domain.errors import TqError

SECONDS_PER_UNIT = {"second": 1, "minute": 60, "hour": 3600}


@dataclass
class Scheduled:
    """Something that happens when the fake time reaches ``moment``."""

    moment: datetime
    action: Callable[[], None]


@dataclass
class Reminders:
    """What a reminder scenario set up and measured."""

    scheduled: list[Scheduled] = field(default_factory=list)
    toast_log: Path | None = None
    elapsed_seconds: float = 0.0
    stopped_at: datetime | None = None
    race: list[tuple[int, str, str]] = field(default_factory=list)  # code, stdout, stderr


@pytest.fixture
def reminders() -> Reminders:
    """The state of one reminder scenario."""
    return Reminders()


class PerThreadOutput(io.TextIOBase):
    """A stream that keeps what each thread writes apart, so two commands can run at once."""

    def __init__(self) -> None:
        self._buffers: dict[int, io.StringIO] = {}

    def text_of_this_thread(self) -> str:
        """Everything the calling thread wrote so far."""
        return self._buffers.setdefault(threading.get_ident(), io.StringIO()).getvalue()

    def write(self, text: str, /) -> int:
        self._buffers.setdefault(threading.get_ident(), io.StringIO()).write(text)
        return len(text)

    def flush(self) -> None:
        """Nothing is buffered here."""


def _moment_of_day(world: World, hour: str, minute: str, second: str) -> datetime:
    """The scenario's date at the given wall-clock time, naive, as ``World.wall_clock`` holds it."""
    return world.wall_clock.replace(hour=int(hour), minute=int(minute), second=int(second))


def _take_lock(world: World, surroundings: Surroundings) -> None:
    lock = sqlite3.connect(world.db_path, isolation_level=None)
    lock.execute("BEGIN IMMEDIATE")
    surroundings.lock = lock


def _release_lock(surroundings: Surroundings) -> None:
    lock = surroundings.lock
    assert lock is not None, "no lock is held"
    lock.execute("ROLLBACK")
    lock.close()
    surroundings.lock = None


def _use_path_with_only(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, reminders: Reminders, status: int | None
) -> None:
    """Make ``PATH`` a folder with only the fake ``powershell.exe`` (``None``: an empty folder)."""
    folder = tmp_path / "fake-powershell-folder"
    folder.mkdir()
    if status is not None:
        reminders.toast_log = tmp_path / "toasts.jsonl"
        install_fake_powershell(folder, reminders.toast_log, status)
    monkeypatch.setenv("PATH", str(folder))


def _notifications(reminders: Reminders) -> list[tuple[str, list[str]]]:
    assert reminders.toast_log is not None, "the scenario did not install the fake powershell.exe"
    return shown_notifications(reminders.toast_log)


# --- Given -------------------------------------------------------------------


@given(
    parsers.re(
        r"the local time is now (?P<hour>\d{2}):(?P<minute>\d{2}):(?P<second>\d{2})$",
    )
)
def _given_time_with_seconds(world: World, hour: str, minute: str, second: str) -> None:
    world.wall_clock = _moment_of_day(world, hour, minute, second)


@given(
    parsers.re(
        r"the user will run `(?P<command>[^`]+)` in another terminal at "
        r"(?P<hour>\d{2}):(?P<minute>\d{2}):(?P<second>\d{2})$"
    )
)
def _given_command_in_another_terminal(
    world: World, reminders: Reminders, command: str, hour: str, minute: str, second: str
) -> None:
    moment = _moment_of_day(world, hour, minute, second)

    def run_there() -> None:
        world.wall_clock = moment  # that terminal's command sees that moment
        world.run_aside(command)

    reminders.scheduled.append(Scheduled(moment.astimezone(), run_there))


@given(
    parsers.re(
        r"another program will hold a write lock on the task database from "
        r"(?P<from_hour>\d{2}):(?P<from_minute>\d{2}):(?P<from_second>\d{2}) to "
        r"(?P<to_hour>\d{2}):(?P<to_minute>\d{2}):(?P<to_second>\d{2})$"
    )
)
def _given_lock_will_be_held(
    world: World,
    reminders: Reminders,
    surroundings: Surroundings,
    from_hour: str,
    from_minute: str,
    from_second: str,
    to_hour: str,
    to_minute: str,
    to_second: str,
) -> None:
    taken = _moment_of_day(world, from_hour, from_minute, from_second).astimezone()
    released = _moment_of_day(world, to_hour, to_minute, to_second).astimezone()
    reminders.scheduled.append(Scheduled(taken, lambda: _take_lock(world, surroundings)))
    reminders.scheduled.append(Scheduled(released, lambda: _release_lock(surroundings)))


@given(parsers.re(r"another program holds a write lock on the task database$"))
def _given_lock_held_now(
    world: World,
    reminders: Reminders,
    surroundings: Surroundings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _take_lock(world, surroundings)
    run_unmeasured = world.run

    def run_measured(
        argv: list[str], stdin_text: str = "", stdin: io.StringIO | None = None
    ) -> int:
        started = time.monotonic()
        try:
            return run_unmeasured(argv, stdin_text, stdin)
        finally:
            reminders.elapsed_seconds = time.monotonic() - started

    monkeypatch.setattr(world, "run", run_measured)


@given(parsers.re(r"the data location exists and holds no task database$"))
def _given_location_without_database(world: World) -> None:
    world.db_path.parent.mkdir(parents=True)


@given(parsers.re(r"Windows PowerShell can show notifications$"))
def _given_powershell_works(
    reminders: Reminders, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _use_path_with_only(monkeypatch, tmp_path, reminders, status=0)


@given(
    parsers.re(
        r"Windows PowerShell ends with status (?P<status>\d+) when it is asked to show a "
        r"notification$"
    )
)
def _given_powershell_fails(
    reminders: Reminders, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, status: str
) -> None:
    _use_path_with_only(monkeypatch, tmp_path, reminders, status=int(status))


@given(parsers.re(r"`powershell.exe` cannot be found$"))
def _given_powershell_missing(
    reminders: Reminders, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _use_path_with_only(monkeypatch, tmp_path, reminders, status=None)


# --- When --------------------------------------------------------------------


@when(
    parsers.re(
        r"the user runs `tq (?P<words>watch(?: [^`]+)?)` for (?P<count>\d+) "
        r"(?P<unit>second|minute|hour)s? and then presses Ctrl-C$"
    )
)
def _when_watch_runs_then_ctrl_c(
    world: World, reminders: Reminders, words: str, count: str, unit: str
) -> None:
    from tq.cli.watch import run_watch  # late, so a missing module fails this step

    argv = shlex.split(words)[1:]
    duration = int(count) * SECONDS_PER_UNIT[unit]
    start = world.now
    fake_now = [start]
    slept = [0.0]

    def clock() -> datetime:
        return fake_now[0]

    def sleep(seconds: float) -> None:
        fake_now[0] += timedelta(seconds=seconds)
        slept[0] += seconds
        due = sorted(
            (item for item in reminders.scheduled if item.moment <= fake_now[0]),
            key=lambda item: item.moment,
        )
        for item in due:
            reminders.scheduled.remove(item)
            item.action()
        if slept[0] >= duration:
            raise KeyboardInterrupt

    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = run_watch(argv, start, world.settings, clock, sleep)
        except TqError as error:  # reported as `tq.cli.main` reports it
            print(f"{world.settings.command}: {error}", file=sys.stderr)
            code = 1
    world.exit_code, world.stdout, world.stderr = code, out.getvalue(), err.getvalue()
    world.exit_codes.append(code)
    world.outputs.append(world.stdout)


@when(parsers.re(r"two `tq watch --once` commands start before either has finished$"))
def _when_two_checks_together(world: World, reminders: Reminders) -> None:
    from tq import cli

    out, err = PerThreadOutput(), PerThreadOutput()
    results: dict[int, tuple[int, str, str]] = {}
    errors: list[BaseException] = []
    barrier = threading.Barrier(2)

    def check(number: int) -> None:
        try:
            barrier.wait()
            code = cli.main(["watch", "--once"], io.StringIO(""), world.now, world.settings)
            results[number] = (code, out.text_of_this_thread(), err.text_of_this_thread())
        except BaseException as error:  # re-raised below, in the step's own thread
            errors.append(error)

    threads = [threading.Thread(target=check, args=(number,)) for number in (1, 2)]
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    if errors:
        raise errors[0]
    reminders.race = [results[1], results[2]]
    world.exit_codes.extend(code for code, _, _ in reminders.race)


@when(
    parsers.re(
        r"the user runs `tq watch --once` and the program reading its output has already "
        r"closed the pipe$"
    )
)
def _when_watch_reader_gone(world: World) -> None:
    _run_into_pipe(world, ["watch", "--once"], read_first_line=False)


class _CountingPipeOutput(io.TextIOWrapper):
    """A line-buffered pipe end that counts the lines written to it."""

    lines = 0

    def write(self, text: str, /) -> int:
        self.lines += text.count("\n")
        return super().write(text)


@when(
    parsers.re(
        r"the user runs `tq watch` and the program reading its output closes the pipe after "
        r"the first reminder line$"
    )
)
def _when_running_watch_reader_goes_away(world: World, reminders: Reminders) -> None:
    from tq.cli import exits
    from tq.cli.watch import run_watch  # late, so a missing module fails this step

    read_end, write_end = os.pipe()
    reader = threading.Thread(target=_read_one_line_then_close, args=(read_end,))
    reader.start()
    stdout = _CountingPipeOutput(io.FileIO(write_end, "w"), encoding="utf-8", line_buffering=True)
    fake_now = [world.now]
    sleeps = [0]

    def clock() -> datetime:
        return fake_now[0]

    def sleep(seconds: float) -> None:
        # The reader has the first reminder line and has closed before the next check writes.
        if stdout.lines:
            reader.join(timeout=10)
        fake_now[0] += timedelta(seconds=seconds)
        reminders.stopped_at = fake_now[0]
        sleeps[0] += 1
        if sleeps[0] > 100:  # a watch that never ends must fail, not hang
            raise KeyboardInterrupt

    err = io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(err):
        code = exits.finish(
            lambda: run_watch([], world.now, world.settings, clock, sleep),
            stdout,
            world.settings.command,
        )
    reader.join(timeout=10)
    with contextlib.suppress(OSError):  # the buffer may still hold text for the closed pipe
        stdout.close()
    world.exit_code, world.stdout, world.stderr = code, "", err.getvalue()
    world.exit_codes.append(code)
    # The user's next check happens when the watch stopped (naive local, as wall_clock holds it).
    world.wall_clock = fake_now[0].astimezone().replace(tzinfo=None)


@then(
    parsers.re(
        r"the command exits with status 141 at the (?P<hour>\d{2}):(?P<minute>\d{2}) check, "
        r"its next reminder$"
    )
)
def _then_exits_141_at_check(world: World, reminders: Reminders, hour: str, minute: str) -> None:
    assert world.exit_code == 141, world.stderr
    assert reminders.stopped_at is not None
    assert reminders.stopped_at.astimezone().strftime("%H:%M:%S") == f"{hour}:{minute}:00"


# --- Then: what a command printed --------------------------------------------


@then(parsers.re(r"standard output is empty$"))
def _then_stdout_empty(world: World) -> None:
    assert world.exit_code is not None
    assert world.stdout == ""


@then(parsers.re(r"standard error is empty$"))
def _then_stderr_is_empty(world: World) -> None:
    assert world.exit_code is not None
    assert world.stderr == ""


@then(parsers.re(r"standard error is one line, starting `(?P<start>[^`]+)`$"))
def _then_stderr_is_one_line_starting(world: World, start: str) -> None:
    lines = world.stderr.splitlines()
    assert len(lines) == 1, world.stderr
    assert lines[0].startswith(start), world.stderr


@then(parsers.re(r"standard error starts with `(?P<text>[^`]+)`$"))
def _then_stderr_starts_with(world: World, text: str) -> None:
    assert world.stderr.startswith(text), world.stderr


@then(parsers.re(r"standard error holds the line `(?P<line>[^`]+)`$"))
def _then_stderr_holds_line(world: World, line: str) -> None:
    assert line in world.stderr.splitlines(), world.stderr


@then(parsers.re(r"standard error holds the line `(?P<line>[^`]+)` and no other text$"))
def _then_stderr_holds_only_line(world: World, line: str) -> None:
    # Ctrl-C adds an empty line (D5); an empty line is not text.
    texts = [text for text in world.stderr.splitlines() if text.strip()]
    assert texts == [line], world.stderr


@then(parsers.re(r"standard error holds only the line `(?P<line>[^`]+)`$"))
def _then_stderr_is_exactly_line(world: World, line: str) -> None:
    # No Ctrl-C here, so not even an empty line may follow (compare "and no other text").
    assert world.stderr == line + "\n", world.stderr


@then(parsers.re(r"standard error holds the line `(?P<line>[^`]+)` exactly once$"))
def _then_stderr_holds_line_once(world: World, line: str) -> None:
    assert world.stderr.splitlines().count(line) == 1, world.stderr


@then(
    parsers.re(
        r"standard output holds the line `(?P<first>[^`]+)` and then the line `(?P<second>[^`]+)`$"
    )
)
def _then_stdout_holds_two_lines(world: World, first: str, second: str) -> None:
    assert world.stdout.splitlines() == [first, second], world.stdout


@then(parsers.re(r"the first `tq watch --once` printed the line `(?P<line>[^`]+)`$"))
def _then_first_check_printed(world: World, line: str) -> None:
    # Any earlier run may be the first check: a reschedule can come between the two checks.
    earlier = [text for output in world.outputs[:-1] for text in output.splitlines()]
    assert line in earlier, world.outputs


@then(parsers.re(r"the options it lists include `--once` and `--toast`$"))
def _then_help_lists_watch_options(world: World) -> None:
    assert world.exit_code == 0, world.stderr
    assert "--once" in world.stdout
    assert "--toast" in world.stdout


@then(parsers.re(r"the data location still does not exist$"))
def _then_data_location_absent(world: World) -> None:
    assert world.exit_code is not None
    assert not (world.data_home / world.settings.data_directory).exists()


@then(parsers.re(r"standard output and standard error are empty$"))
def _then_both_streams_empty(world: World) -> None:
    assert world.exit_code is not None
    assert world.stdout == ""
    assert world.stderr == ""


@then(parsers.re(r"the data location still holds no task database$"))
def _then_location_without_database(world: World) -> None:
    assert world.exit_code is not None
    assert world.db_path.parent.is_dir()
    assert not world.db_path.exists(), list(world.db_path.parent.iterdir())


@then(parsers.re(r"the command exits with status 0 within one second$"))
def _then_exits_quickly(world: World, reminders: Reminders) -> None:
    assert world.exit_code == 0, world.stderr
    assert reminders.elapsed_seconds < 1.0, reminders.elapsed_seconds


@then(
    parsers.re(r"after the lock is released, `tq watch --once` prints the line `(?P<line>[^`]+)`$")
)
def _then_after_release_watch_prints(world: World, surroundings: Surroundings, line: str) -> None:
    _release_lock(surroundings)
    assert world.run(["watch", "--once"]) == 0, world.stderr
    assert line in world.stdout.splitlines(), world.stdout


# --- Then: two checks at once, and a closed pipe ---------------------------------


@then(parsers.re(r"the task's `due` line appears in the output of exactly one of them$"))
def _then_line_in_one_output(reminders: Reminders) -> None:
    assert len(reminders.race) == 2
    with_line = [out for _, out, _ in reminders.race if "due #1  call mom" in out]
    assert len(with_line) == 1, reminders.race


@then(parsers.re(r"both commands exit with status 0$"))
def _then_both_exit_zero(reminders: Reminders) -> None:
    assert [code for code, _, _ in reminders.race] == [0, 0], reminders.race


@then(parsers.re(r"a second `tq watch --once` exits with status 0 and prints nothing$"))
def _then_second_check_is_silent(world: World) -> None:
    assert world.run(["watch", "--once"]) == 0, world.stderr
    assert world.stdout == ""


# --- Then: Windows notifications -----------------------------------------------


@then(
    parsers.re(
        r"a Windows notification is shown with the title `(?P<title>[^`]+)` and the text "
        r"`(?P<text>[^`]+)`$"
    )
)
def _then_notification_with_title_and_text(reminders: Reminders, title: str, text: str) -> None:
    assert _notifications(reminders) == [(title, [text])]


@then(parsers.re(r"a Windows notification is shown with the text `(?P<text>[^`]+)`$"))
def _then_notification_with_text(reminders: Reminders, text: str) -> None:
    shown = _notifications(reminders)
    assert len(shown) == 1, shown
    assert shown[0][1] == [text]


@then(
    parsers.re(
        r"exactly one Windows notification is shown, with the title `(?P<title>[^`]+)` and the "
        r"text lines `(?P<first>[^`]+)` and `(?P<second>[^`]+)`$"
    )
)
def _then_one_notification_two_lines(
    reminders: Reminders, title: str, first: str, second: str
) -> None:
    assert _notifications(reminders) == [(title, [first, second])]


@then(parsers.re(r"no Windows notification is shown$"))
def _then_no_notification(world: World, reminders: Reminders) -> None:
    assert world.exit_code is not None
    assert _notifications(reminders) == []
