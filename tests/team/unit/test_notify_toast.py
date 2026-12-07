"""The notifier's Windows toast (D4), against a fake ``powershell.exe``."""

import stat
from pathlib import Path

import pytest

from notify_lib.settings import NotifierError
from notify_lib.toast import show_toast
from team_support.fake_powershell import install_fake_powershell, notification_of, recorded_calls


def fake_folder(tmp_path: Path, status: int = 0) -> tuple[Path, Path]:
    folder = tmp_path / "bin"
    log = tmp_path / "calls.jsonl"
    install_fake_powershell(folder, log, exit_status=status)
    return folder, log


def test_show_toast_runs_powershell_with_the_encoded_script(tmp_path: Path) -> None:
    folder, log = fake_folder(tmp_path)
    show_toast("Title", "Body", str(folder), 10)
    (call,) = recorded_calls(log)
    assert "-EncodedCommand" in call["args"]


def test_show_toast_shows_the_title_and_the_body(tmp_path: Path) -> None:
    folder, log = fake_folder(tmp_path)
    show_toast("G2: build", "line one\nline two", str(folder), 10)
    (call,) = recorded_calls(log)
    assert notification_of(call["xml"]) == ("G2: build", ["line one", "line two"])
    assert 'scenario="reminder"' in call["xml"]
    assert "dismiss" in call["xml"]


def test_show_toast_shows_the_first_10_lines_only(tmp_path: Path) -> None:
    folder, log = fake_folder(tmp_path)
    lines = [f"line {n}" for n in range(1, 15)]
    show_toast("T", "\n".join(lines), str(folder), 10)
    (call,) = recorded_calls(log)
    assert notification_of(call["xml"])[1] == lines[:10]


def test_show_toast_escapes_markup_in_the_xml(tmp_path: Path) -> None:
    folder, log = fake_folder(tmp_path)
    show_toast("a<b>&", "<id> & more", str(folder), 10)
    (call,) = recorded_calls(log)
    assert notification_of(call["xml"]) == ("a<b>&", ["<id> & more"])


def test_show_toast_looks_the_program_up_on_the_environment_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder, log = fake_folder(tmp_path)
    monkeypatch.setenv("PATH", str(folder))
    show_toast("T", "B", None, 10)
    assert len(recorded_calls(log)) == 1


def test_failure_program_not_found(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(NotifierError) as error:
        show_toast("T", "B", str(empty), 10)
    assert str(error.value) == "powershell.exe was not found"


def test_failure_program_does_not_finish(tmp_path: Path) -> None:
    folder = tmp_path / "bin"
    folder.mkdir()
    program = folder / "powershell.exe"
    program.write_text("#!/bin/sh\nsleep 5\n", encoding="utf-8")
    program.chmod(program.stat().st_mode | stat.S_IXUSR)
    with pytest.raises(NotifierError) as error:
        show_toast("T", "B", str(folder), 0.3)
    assert str(error.value) == "powershell.exe did not finish within 0.3 seconds"


def test_failure_program_cannot_be_started(tmp_path: Path) -> None:
    folder = tmp_path / "bin"
    folder.mkdir()
    program = folder / "powershell.exe"
    program.write_text("#!/no/such/interpreter\n", encoding="utf-8")
    program.chmod(program.stat().st_mode | stat.S_IXUSR)
    with pytest.raises(NotifierError) as error:
        show_toast("T", "B", str(folder), 10)
    assert str(error.value).startswith("powershell.exe could not be started: ")


def test_failure_program_ends_with_a_status(tmp_path: Path) -> None:
    folder, _ = fake_folder(tmp_path, status=3)
    with pytest.raises(NotifierError) as error:
        show_toast("T", "B", str(folder), 10)
    assert str(error.value) == "powershell.exe ended with status 3"
