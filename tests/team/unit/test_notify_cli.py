"""``notify.py send`` and ``init``, usage errors, and no token in any output (D3, D10)."""

import errno
import os
import subprocess
import sys
from pathlib import Path

import pytest

from team_support.fake_http import fake_server
from team_support.fake_powershell import shown_notifications
from team_support.notifier_files import fake_token
from team_support.notify_env import (
    SCRIPT,
    UUID,
    RecordedList,
    fast_clock,
    make_env,
    run_main,
    running_watchdog,
    sent_text,
)

FAILED_ANSWER = b'{"ok": false, "error_code": 400, "description": "bad"}'


def test_send_sends_the_notice_and_records_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        telegram.queue(200, b'{"ok": true}')
        env = make_env(tmp_path, telegram_api=telegram.url)
        status, out, err = run_main(env, ["send", "--title", "G2: x", "--text", "all done"], capsys)
        request = telegram.requests[0]
    assert (status, out, err) == (0, "notice sent\n", "")
    assert request.method == "POST"
    assert request.path == f"/bot{fake_token()}/sendMessage"
    assert sent_text(request.body) == "<b>G2: x</b>\n\nall done"
    assert shown_notifications(env.ps_log) == [("G2: x", ["all done"])]
    assert (env.state / "last-notice").exists()


def test_send_escapes_the_brief(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        status, _, _ = run_main(env, ["send", "--title", "t", "--text", "<id> & co"], capsys)
        request = telegram.requests[0]
    assert status == 0
    assert sent_text(request.body) == "<b>t</b>\n\n&lt;id&gt; &amp; co"


def test_send_reads_the_brief_from_a_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    brief = tmp_path / "brief.txt"
    brief.write_text("from a file", encoding="utf-8")
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        status, out, _ = run_main(env, ["send", "--title", "t", "--file", str(brief)], capsys)
        request = telegram.requests[0]
    assert (status, out) == (0, "notice sent\n")
    assert sent_text(request.body) == "<b>t</b>\n\nfrom a file"


def test_send_names_a_file_it_cannot_read(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "missing.txt"
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        status, out, err = run_main(env, ["send", "--title", "t", "--file", str(missing)], capsys)
        assert telegram.requests == []
    assert (status, out) == (1, "")
    assert err == f"notify: cannot read {missing}: {os.strerror(errno.ENOENT)}\n"


def test_send_warns_when_the_toast_fails_and_still_sends(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, powershell=False, telegram_api=telegram.url)
        status, out, err = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
        assert len(telegram.requests) == 1
    assert (status, out) == (0, "notice sent\n")
    assert err == "notify: the desktop notice failed: powershell.exe was not found\n"


def test_send_without_a_toast_setting_shows_none(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url, extra_tables="[desktop]\ntoast = false")
        status, _, _ = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
    assert status == 0
    assert shown_notifications(env.ps_log) == []


def test_a_failed_send_says_why_and_leaves_the_watchdog_running(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram, fake_server() as checks:
        telegram.queue(400, FAILED_ANSWER)
        env = make_env(
            tmp_path,
            telegram_api=telegram.url,
            ping_url=f"{checks.url}/ping/{UUID}",
            api_key="k",
            checks_api=checks.url,
        )
        with running_watchdog(env.state, tmp_path / "exited") as proc:
            status, out, err = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
            assert proc.poll() is None
        assert checks.requests == []
    assert (status, out) == (1, "")
    assert err == "notify: the notice was not sent: Telegram answered 400: bad\n"
    assert not (env.state / "last-notice").exists()


def test_a_missing_settings_file_is_a_settings_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    env = make_env(tmp_path, config=False)
    status, out, err = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
    assert (status, out) == (1, "")
    assert err == (
        f"notify: the notifier is not set up: {env.config} does not exist (run: notify.py init)\n"
    )


def test_fitness_3_send_stops_the_watchdog_before_the_pause_request(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = tmp_path / "exited"
    with fake_server() as telegram, fake_server() as checks:
        seen = RecordedList(marker)
        checks.requests = seen
        env = make_env(
            tmp_path,
            telegram_api=telegram.url,
            ping_url=f"{checks.url}/ping/{UUID}",
            api_key="key-1",
            checks_api=checks.url,
        )
        with running_watchdog(env.state, marker) as proc:
            status, out, err = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
            pid = proc.pid
    assert (status, err) == (0, "")
    assert out == f"notice sent\nwatchdog {pid} stopped\ncheck paused\n"
    assert [(r.method, r.path) for r in seen] == [("POST", f"/api/v3/checks/{UUID}/pause")]
    assert seen[0].headers["x-api-key"] == "key-1"
    assert seen.marker_seen == [True]


def test_send_warns_when_the_pause_fails_and_keeps_its_status(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram, fake_server() as checks:
        checks.queue(500)
        env = make_env(
            tmp_path,
            telegram_api=telegram.url,
            ping_url=f"{checks.url}/ping/{UUID}",
            api_key="k",
            checks_api=checks.url,
        )
        with running_watchdog(env.state, tmp_path / "exited") as proc:
            status, out, err = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
            pid = proc.pid
    assert status == 0
    assert out == f"notice sent\nwatchdog {pid} stopped\n"
    assert err == "notify: the check was not paused: healthchecks.io answered HTTP 500\n"


def test_send_warns_when_the_watchdog_does_not_stop_and_sends_no_pause(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    with fake_server() as telegram, fake_server() as checks:
        env = make_env(
            tmp_path,
            telegram_api=telegram.url,
            ping_url=f"{checks.url}/ping/{UUID}",
            api_key="k",
            checks_api=checks.url,
        )
        with running_watchdog(env.state, tmp_path / "exited", ignore_term=True) as proc:
            fast_clock(monkeypatch)
            status, out, err = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
            pid = proc.pid
        assert checks.requests == []
    assert (status, out) == (0, "notice sent\n")
    assert err == f"notify: watchdog {pid} did not stop within 15 seconds\n"


def test_send_warns_when_there_is_no_api_key(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url, ping_url=f"{telegram.url}/ping/{UUID}")
        with running_watchdog(env.state, tmp_path / "exited"):
            status, _, err = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
    assert status == 0
    assert err == f"notify: the check was not paused: {env.config} lacks healthchecks.api_key\n"


def test_init_writes_the_template_and_refuses_to_overwrite_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    env = make_env(tmp_path, config=False)
    status, out, err = run_main(env, ["init"], capsys)
    assert (status, err) == (0, "")
    assert out == f"wrote {env.config}; fill in its values\n"
    assert env.config.stat().st_mode & 0o777 == 0o600
    status, out, err = run_main(env, ["init"], capsys)
    assert (status, out) == (1, "")
    assert err == f"notify: {env.config} already exists\n"


def test_the_script_runs_as_a_command(tmp_path: Path) -> None:
    env = make_env(tmp_path, config=False)
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "init"],
        env={**os.environ, **env.environ},
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert (done.returncode, done.stderr) == (0, "")
    assert done.stdout.startswith("wrote ")


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["bogus"],
        ["send", "--title", "t"],
        ["send", "--title", "t", "--text", "a", "--file", "b"],
        ["send", "--text", "a"],
    ],
)
def test_a_usage_error_exits_with_status_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: list[str]
) -> None:
    env = make_env(tmp_path, config=False)
    with pytest.raises(SystemExit) as stop:
        run_main(env, argv, capsys)
    out, err = capsys.readouterr()
    assert stop.value.code == 2
    assert out == ""
    assert "usage:" in err


@pytest.mark.parametrize("failure", ["refused", "no-answer", "no-connection", "wrong-mode"])
def test_the_token_is_in_no_output_of_a_failing_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], failure: str
) -> None:
    with fake_server() as telegram:
        settings: dict[str, object] = {"telegram_api": telegram.url}
        if failure == "refused":
            telegram.queue(400, FAILED_ANSWER)
        if failure == "no-answer":
            telegram.never_answer()
            settings["extra_top"] = "timeout_seconds = 0.3"
        if failure == "no-connection":
            settings["telegram_api"] = "http://127.0.0.1:1"
        if failure == "wrong-mode":
            settings["mode"] = 0o644
        env = make_env(tmp_path, **settings)
        status, out, err = run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
    assert status == 1
    assert err.startswith("notify: ")
    assert fake_token() not in out + err
    assert fake_token().split(":")[1] not in out + err
