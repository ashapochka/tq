"""Tests of the toast lines (design D5): the fake's record, ``take_toasts``, the runner's
comparison of ``~`` lines and explore's display of them."""

import base64
import subprocess
from pathlib import Path

import pytest

from qa_lib.explore import explore
from qa_lib.fake_powershell import install_fake_powershell, take_toasts
from support.qa_fakes import fake_command, run_one, scenario

NOTIFY_TQ = """\
#!{python}
import base64, subprocess, sys

args = sys.argv[1:]
if args[:1] == ["notify"]:
    title, body = args[1], args[2].replace("|", "\\n")
    xml = f"<toast><binding><text>{{title}}</text><text>{{body}}</text></binding></toast>"
    payload = base64.b64encode(xml.encode("utf-8")).decode("ascii")
    done = subprocess.run(["powershell.exe"], input=payload, capture_output=True, text=True)
    sys.stderr.write(done.stderr)
    print("sent")
elif args[:1] == ["quiet"]:
    print("quiet")
"""


@pytest.fixture
def tq(tmp_path: Path) -> Path:
    return fake_command(tmp_path / "fake-tq", NOTIFY_TQ)


def xml_of(title: str, body: str) -> str:
    xml = f"<toast><text>{title}</text><text>{body}</text></toast>"
    return base64.b64encode(xml.encode("utf-8")).decode("ascii")


# --- the fake and take_toasts -----------------------------------------------------------------


def test_take_toasts_is_empty_when_nothing_was_recorded(tmp_path: Path) -> None:
    assert take_toasts(tmp_path) == []


def test_take_toasts_returns_the_recorded_lines_and_deletes_the_file(tmp_path: Path) -> None:
    (tmp_path / "toasts.txt").write_text("Title\nline one\n\nline three\n", encoding="utf-8")
    assert take_toasts(tmp_path) == ["Title", "line one", "", "line three"]
    assert not (tmp_path / "toasts.txt").exists()
    assert take_toasts(tmp_path) == []


def test_the_fake_records_the_title_and_the_text_lines_of_each_toast(tmp_path: Path) -> None:
    bin_folder = tmp_path / "bin"
    install_fake_powershell(bin_folder, "ok")
    for title, body in (("First", "a\nb"), ("Second", "c")):
        done = subprocess.run(
            [str(bin_folder / "powershell.exe")],
            input=xml_of(title, body),
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0
    assert take_toasts(bin_folder) == ["First", "a", "b", "Second", "c"]


def test_the_failing_fake_records_too_and_then_fails(tmp_path: Path) -> None:
    bin_folder = tmp_path / "bin"
    install_fake_powershell(bin_folder, "fail")
    done = subprocess.run(
        [str(bin_folder / "powershell.exe")],
        input=xml_of("T", "x"),
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 1
    assert "fake powershell failed" in done.stderr
    assert take_toasts(bin_folder) == ["T", "x"]


# --- the runner's comparison -------------------------------------------------------------------


def test_a_command_whose_toast_matches_its_tilde_lines_passes(tq: Path, tmp_path: Path) -> None:
    text = "@fake-powershell\n$ tq notify Due a|b\nsent\n~ Due\n~ a\n~ b\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_lone_tilde_is_an_empty_toast_line(tq: Path, tmp_path: Path) -> None:
    text = "@fake-powershell\n$ tq notify Due a||b\nsent\n~ Due\n~ a\n~\n~ b\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_different_toast_fails_with_the_toast_message(tq: Path, tmp_path: Path) -> None:
    text = "@fake-powershell\n$ tq notify Due a\nsent\n~ Due\n~ other\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "FAIL"
    assert "QA-001" in result.message
    assert "toast: " in result.message
    assert "'other'" in result.message
    assert "'a'" in result.message


def test_a_toast_that_was_not_expected_fails(tq: Path, tmp_path: Path) -> None:
    text = "@fake-powershell\n$ tq notify Due a\nsent\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "FAIL"
    assert "toast: " in result.message


def test_an_expected_toast_that_was_not_shown_fails(tq: Path, tmp_path: Path) -> None:
    text = "@fake-powershell\n$ tq quiet\nquiet\n~ Due\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "FAIL"
    assert "toast: " in result.message


def test_each_command_has_its_own_toasts(tq: Path, tmp_path: Path) -> None:
    text = (
        "@fake-powershell\n$ tq notify One x\nsent\n~ One\n~ x\n"
        "$ tq notify Two y\nsent\n~ Two\n~ y\n$ tq quiet\nquiet\n"
    )
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_the_toasts_of_a_parallel_group_are_not_charged_to_the_next_command(
    tq: Path, tmp_path: Path
) -> None:
    text = (
        "@fake-powershell\n@parallel 2\n$ tq notify One x\nsent\n$ tq notify Two y\nsent\n"
        "$ tq quiet\nquiet\n"
    )
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


# --- explore ------------------------------------------------------------------------------------


def test_explore_shows_the_toast_lines_after_the_error_lines(tq: Path, tmp_path: Path) -> None:
    parsed = scenario("@fake-powershell\n$ tq notify Due a|b\n")
    lines = explore(parsed, tq, tmp_path / "work", 20)
    assert lines == [
        "## QA-001 T",
        "$ tq notify Due a|b",
        "sent",
        "~ Due",
        "~ a",
        "~ b",
        "[exit 0]",
    ]
