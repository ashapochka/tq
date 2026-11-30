"""Tests of the reminder service: the claim on a throwaway data home and the notification.

The notification tests put only a fake ``powershell.exe`` (or nothing) on PATH: the real one
on this machine must never be started.
"""

import sqlite3
import time
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from support.configuration import configured_settings
from support.fake_powershell import install_fake_powershell, shown_notifications
from tq.service.reminders import claim_reminders, show_desktop_notification
from tq.storage.desktop import DesktopNotificationError
from tq.storage.environment import Environment
from tq.storage.paths import DataDirectoryError, database_location
from tq.storage.task_store import TaskStore

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)


@pytest.fixture
def data_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    home = tmp_path / "share"
    monkeypatch.setenv("XDG_DATA_HOME", str(home))
    return home


def test_a_due_task_in_the_users_database_is_claimed_once(data_home: Path) -> None:
    path = database_location(Environment.of_this_process(), SETTINGS)
    path.parent.mkdir(parents=True)
    store = TaskStore(path, SETTINGS)
    task = store.add("pay rent", NOW - timedelta(minutes=5), NOW - timedelta(days=1))
    store.close()
    assert claim_reminders(SETTINGS, NOW) == [task]
    assert claim_reminders(SETTINGS, NOW) == []


def test_a_busy_database_gives_an_empty_claim_and_the_task_is_claimed_later(
    data_home: Path,
) -> None:
    path = database_location(Environment.of_this_process(), SETTINGS)
    path.parent.mkdir(parents=True)
    store = TaskStore(path, SETTINGS)
    task = store.add("pay rent", NOW - timedelta(minutes=5), NOW - timedelta(days=1))
    store.close()
    lock = sqlite3.connect(path, isolation_level=None)
    try:
        lock.execute("BEGIN IMMEDIATE")
        started = time.monotonic()
        assert claim_reminders(SETTINGS, NOW) == []
        assert time.monotonic() - started < SETTINGS.reminder_busy_timeout_seconds + 2
        lock.execute("ROLLBACK")
    finally:
        lock.close()
    assert claim_reminders(SETTINGS, NOW) == [task]


def test_a_claim_with_no_database_creates_nothing(data_home: Path) -> None:
    assert claim_reminders(SETTINGS, NOW) == []
    assert not data_home.exists()


def test_a_data_home_under_mnt_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", "/mnt/tq-test-nonexistent")
    with pytest.raises(DataDirectoryError):
        claim_reminders(SETTINGS, NOW)


def test_a_notification_is_shown_through_powershell_on_the_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log = tmp_path / "log.jsonl"
    install_fake_powershell(tmp_path / "bin", log)
    monkeypatch.setenv("PATH", str(tmp_path / "bin"))
    show_desktop_notification(SETTINGS, "tq: 1 task due", ["#1  pay rent"])
    assert shown_notifications(log) == [("tq: 1 task due", ["#1  pay rent"])]


def test_a_failed_notification_is_reported_with_its_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    install_fake_powershell(tmp_path / "bin", tmp_path / "log.jsonl", exit_status=1)
    monkeypatch.setenv("PATH", str(tmp_path / "bin"))
    with pytest.raises(DesktopNotificationError, match="ended with status 1"):
        show_desktop_notification(SETTINGS, "t", ["l"])


def test_no_powershell_on_the_path_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "empty").mkdir()
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    with pytest.raises(DesktopNotificationError, match="was not found"):
        show_desktop_notification(SETTINGS, "t", ["l"])


def test_the_toast_timeout_comes_from_the_settings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = tmp_path / "bin"
    folder.mkdir()
    program = folder / "powershell.exe"
    # Absolute path to sleep: the child must not need PATH to find it.
    program.write_text("#!/bin/sh\nexec /bin/sleep 5\n", encoding="utf-8")
    program.chmod(0o755)
    monkeypatch.setenv("PATH", str(folder))
    quick = replace(SETTINGS, toast_timeout_seconds=0.3)
    with pytest.raises(DesktopNotificationError, match=r"did not finish within 0\.3 seconds"):
        show_desktop_notification(quick, "t", ["l"])
