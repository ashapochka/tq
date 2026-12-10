"""End-to-end: the installed ``tq watch`` reminds a task once, and never starts a real PowerShell.

Every run uses a throwaway data home. The ``--toast`` test puts a folder holding only the fake
``powershell.exe`` on ``PATH``: this machine's own ``PATH`` has the real one, and a test must never
show the user a notification.
"""

import re
import signal
import sqlite3
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

from support.e2e_helpers import database_path
from support.fake_powershell import install_fake_powershell, shown_notifications

Run = Callable[..., subprocess.CompletedProcess[str]]
START_LINE = "Watching for due tasks every 30 seconds. Press Ctrl-C to stop."
DUE_LINE = re.compile(r"due #1  call mom  \(\w{3} \d{1,2} \w{3}( \d{4})? \d{2}:\d{2}\)")

HOLD_LOCK = """
import sqlite3, sys, time
lock = sqlite3.connect(sys.argv[1], isolation_level=None)
lock.execute("BEGIN IMMEDIATE")
print("locked", flush=True)
time.sleep(float(sys.argv[2]))
lock.execute("ROLLBACK")
"""


def store_due_task(tq: Run, data_home: Path, title: str = "call mom") -> None:
    """Create the database through the real command, then add a task due a minute ago."""
    assert tq("list").returncode == 0
    connection = sqlite3.connect(database_path(data_home))
    try:
        with connection:
            connection.execute(
                "INSERT INTO tasks (title, created_utc, due_utc) VALUES (?, ?, ?)",
                (title, int(time.time()) - 3600, int(time.time()) - 60),
            )
    finally:
        connection.close()


def test_watch_once_prints_a_due_task_and_then_nothing(tq: Run, data_home: Path) -> None:
    store_due_task(tq, data_home)
    first = tq("watch", "--once")
    assert first.returncode == 0, first
    assert DUE_LINE.fullmatch(first.stdout.strip()), first.stdout
    assert first.stderr == ""
    second = tq("watch", "--once")
    assert (second.returncode, second.stdout, second.stderr) == (0, "", "")


def test_two_checks_at_the_same_time_remind_the_task_once(
    tq_executable: Path, tq_env: dict[str, str], tq: Run, data_home: Path
) -> None:
    store_due_task(tq, data_home)
    checks = [
        subprocess.Popen(
            [str(tq_executable), "watch", "--once"],
            env=tq_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for _ in range(2)
    ]
    outputs = [check.communicate(timeout=60) for check in checks]
    assert [check.returncode for check in checks] == [0, 0]
    reminded = [out for out, _ in outputs if DUE_LINE.fullmatch(out.strip())]
    assert len(reminded) == 1, outputs
    assert all(out in ("", reminded[0]) for out, _ in outputs)


def test_watch_once_on_a_busy_database_returns_within_a_second_and_reminds_later(
    tq: Run, data_home: Path
) -> None:
    store_due_task(tq, data_home)
    holder = subprocess.Popen(
        [sys.executable, "-c", HOLD_LOCK, str(database_path(data_home)), "30"],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout is not None
        assert holder.stdout.readline().strip() == "locked"
        started = time.monotonic()
        busy = tq("watch", "--once")
        elapsed = time.monotonic() - started
        assert (busy.returncode, busy.stdout, busy.stderr) == (0, "", "")
        assert elapsed < 1.0, elapsed
    finally:
        holder.terminate()
        holder.communicate(timeout=10)
    later = tq("watch", "--once")
    assert later.returncode == 0, later
    assert DUE_LINE.fullmatch(later.stdout.strip()), later.stdout


def test_watch_once_toast_shows_one_notification_through_the_fake_powershell(
    tq: Run, tq_env: dict[str, str], data_home: Path, tmp_path: Path
) -> None:
    store_due_task(tq, data_home)
    log = tmp_path / "toasts.jsonl"
    install_fake_powershell(tmp_path / "only-the-fake", log)
    env = {**tq_env, "PATH": str(tmp_path / "only-the-fake")}
    result = tq("watch", "--once", "--toast", env=env)
    assert result.returncode == 0, result
    assert DUE_LINE.fullmatch(result.stdout.strip()), result.stdout
    assert result.stderr == ""
    assert shown_notifications(log) == [("tq: 1 task due", ["#1  call mom"])]


def test_watch_says_how_to_stop_and_ends_with_status_0_on_ctrl_c(
    tq_executable: Path, tq_env: dict[str, str], data_home: Path
) -> None:
    # A runner started with SIGINT ignored (background job, nohup, some CI) passes
    # that on across exec, and Python then never installs its Ctrl-C handler.
    # A handled signal resets to the default on exec, so while this process handles it
    # the child starts with the default, whatever this process inherited.
    previous = signal.getsignal(signal.SIGINT)
    if previous is signal.SIG_IGN:
        signal.signal(signal.SIGINT, signal.default_int_handler)
    try:
        watching = subprocess.Popen(
            [str(tq_executable), "watch"],
            env=tq_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    finally:
        signal.signal(signal.SIGINT, previous)
    try:
        assert watching.stderr is not None
        assert watching.stderr.readline().rstrip("\n") == START_LINE
        watching.send_signal(signal.SIGINT)
        # The timeout only guards against a hang, it does not measure speed:
        # a loaded parallel run can be slow to end the process.
        out, err = watching.communicate(timeout=60)
    finally:
        if watching.poll() is None:
            watching.kill()
            watching.communicate()
    assert watching.returncode == 0
    assert out == ""
    assert err == "\n"
    assert database_path(data_home).exists()  # the start-up open created it, as every command does
