"""Tests of ``WindowsToast``: Windows notifications through a fake ``powershell.exe``.

Every test gives the toast an environment whose PATH holds only a fake (or nothing): the
real ``powershell.exe`` on this machine must never be started.
"""

import base64
import stat
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from support.fake_powershell import (
    install_fake_powershell,
    recorded_calls,
    shown_notifications,
)
from tq.domain.errors import TqError
from tq.storage.desktop import DesktopNotificationError, WindowsToast
from tq.storage.environment import Environment

TIMEOUT = 5.0


def toast_with_fake(tmp_path: Path, exit_status: int = 0) -> tuple[WindowsToast, Path]:
    """A toast whose PATH holds only a fake ``powershell.exe``, and the fake's log."""
    log = tmp_path / "log.jsonl"
    folder = tmp_path / "bin"
    install_fake_powershell(folder, log, exit_status)
    return WindowsToast(Environment({"PATH": str(folder)}), TIMEOUT), log


def toast_with_program(tmp_path: Path, text: str, timeout: float = TIMEOUT) -> WindowsToast:
    """A toast whose PATH holds a ``powershell.exe`` with the given script text."""
    folder = tmp_path / "bin"
    folder.mkdir()
    program = folder / "powershell.exe"
    program.write_text(text, encoding="utf-8")
    program.chmod(program.stat().st_mode | stat.S_IXUSR)
    return WindowsToast(Environment({"PATH": str(folder)}), timeout)


def reason_of(toast: WindowsToast) -> str:
    with pytest.raises(DesktopNotificationError) as caught:
        toast.show("title", ["line"])
    return str(caught.value)


def test_the_error_is_a_tq_error() -> None:
    assert issubclass(DesktopNotificationError, TqError)


def test_a_notification_reaches_the_program_with_its_title_and_lines(tmp_path: Path) -> None:
    toast, log = toast_with_fake(tmp_path)
    toast.show("tq: 2 tasks due", ["#1  one", "#2  two"])
    assert shown_notifications(log) == [("tq: 2 tasks due", ["#1  one", "#2  two"])]


def test_the_xml_has_the_reminder_form_with_a_dismiss_action(tmp_path: Path) -> None:
    toast, log = toast_with_fake(tmp_path)
    toast.show("T", ["a", "b"])
    root = ET.fromstring(recorded_calls(log)[0]["xml"])
    assert root.tag == "toast"
    assert root.attrib == {"scenario": "reminder"}
    binding = root.find("visual/binding")
    assert binding is not None
    assert binding.attrib == {"template": "ToastGeneric"}
    assert [text.text for text in binding.findall("text")] == ["T", "a\nb"]
    action = root.find("actions/action")
    assert action is not None
    assert action.attrib == {"activationType": "system", "arguments": "dismiss", "content": ""}


TITLES = ["; Remove-Item x; ", "$(calc)", "`whoami`", "</text><text>", "café ✓"]


def test_no_title_changes_the_arguments_and_each_comes_back_exactly(tmp_path: Path) -> None:
    toast, log = toast_with_fake(tmp_path)
    for title in TITLES:
        toast.show(title, ["a line"])
    calls = recorded_calls(log)
    assert len(calls) == len(TITLES)
    assert len({tuple(call["args"]) for call in calls}) == 1
    assert calls[0]["args"][:3] == ["-NoProfile", "-NonInteractive", "-EncodedCommand"]
    shown = shown_notifications(log)
    for title, call, notification in zip(TITLES, calls, shown, strict=True):
        assert call["stdin"].isascii()
        base64.b64decode(call["stdin"], validate=True)
        assert notification == (title, ["a line"])
        assert title not in call["args"]


def test_powershell_not_on_the_path_is_reported(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    toast = WindowsToast(Environment({"PATH": str(empty)}), TIMEOUT)
    assert reason_of(toast) == "powershell.exe was not found"


def test_no_path_at_all_is_reported_as_not_found() -> None:
    assert reason_of(WindowsToast(Environment({}), TIMEOUT)) == "powershell.exe was not found"


def test_a_non_zero_status_is_reported(tmp_path: Path) -> None:
    toast, _ = toast_with_fake(tmp_path, exit_status=3)
    assert reason_of(toast) == "powershell.exe ended with status 3"


def test_a_program_that_does_not_finish_in_time_is_reported(tmp_path: Path) -> None:
    toast = toast_with_program(tmp_path, "#!/bin/sh\nsleep 5\n", timeout=0.3)
    assert reason_of(toast) == "powershell.exe did not finish within 0.3 seconds"


BAD_BYTES = "#!/bin/sh\nprintf '\\377' >&2\nexit 1\n"
BAD_BYTES_OK = "#!/bin/sh\nprintf '\\377'\nprintf '\\377' >&2\nexit 0\n"


def test_error_output_that_is_not_utf8_does_not_hide_the_status(tmp_path: Path) -> None:
    toast = toast_with_program(tmp_path, BAD_BYTES)
    assert reason_of(toast) == "powershell.exe ended with status 1"


def test_output_that_is_not_utf8_is_no_error_when_the_status_is_0(tmp_path: Path) -> None:
    toast = toast_with_program(tmp_path, BAD_BYTES_OK)
    toast.show("title", ["line"])


def test_a_program_that_cannot_be_started_is_reported_with_the_system_reason(
    tmp_path: Path,
) -> None:
    toast = toast_with_program(tmp_path, "#!/nonexistent/interpreter\n")
    assert reason_of(toast) == ("powershell.exe could not be started: No such file or directory")
