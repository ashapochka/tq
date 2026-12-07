"""``notify.py hook``: the Notification hook's titles, skips and stops (D3)."""

import errno
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from team_support.fake_http import fake_server
from team_support.notify_env import SCRIPT, UUID, make_env, run_main, running_watchdog, sent_text

BODY = "Open the session to answer."
sent = sent_text


def payload(kind: str | None, cwd: str | None = "/work/app", message: str = "ls -la") -> str:
    data: dict[str, str] = {"message": message}
    if kind is not None:
        data["notification_type"] = kind
    if cwd is not None:
        data["cwd"] = cwd
    return json.dumps(data)


@pytest.mark.parametrize(
    ("kind", "cwd", "title"),
    [
        ("permission_prompt", "/work/app", "app: needs a permission"),
        ("idle_prompt", "/work/app", "app: waits for you"),
        ("elicitation_dialog", "/work/app", "app: asks a question"),
        (None, "/work/app", "app: needs you"),
        ("permission_prompt", None, "claude: needs a permission"),
        ("permission_prompt", "/work/a&b", "a&amp;b: needs a permission"),
    ],
)
def test_the_hook_sends_a_fixed_body_under_the_title_of_its_type(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    kind: str | None,
    cwd: str | None,
    title: str,
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        status, out, err = run_main(env, ["hook"], capsys, payload(kind, cwd))
        requests = list(telegram.requests)
    assert (status, out, err) == (0, "", "")
    assert [sent(r.body) for r in requests] == [f"<b>{title}</b>\n\n{BODY}"]


def test_the_hook_never_sends_the_message_text(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        run_main(env, ["hook"], capsys, payload("permission_prompt", message="rm -rf /secretplace"))
        body = telegram.requests[0].body
    assert b"secretplace" not in body


def test_the_hook_ignores_any_other_type(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        status, out, err = run_main(env, ["hook"], capsys, payload("auth_success"))
        assert telegram.requests == []
    assert (status, out, err) == (0, "", "")


def test_the_hook_is_silent_without_a_settings_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    env = make_env(tmp_path, config=False)
    assert run_main(env, ["hook"], capsys, payload("permission_prompt")) == (0, "", "")


def test_an_idle_prompt_within_15_minutes_of_a_notice_is_skipped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
        status, out, err = run_main(env, ["hook"], capsys, payload("idle_prompt"))
        assert len(telegram.requests) == 1
    assert (status, out, err) == (0, "", "")


def test_a_permission_prompt_within_15_minutes_of_a_notice_is_still_sent(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        run_main(env, ["send", "--title", "t", "--text", "b"], capsys)
        run_main(env, ["hook"], capsys, payload("permission_prompt"))
        assert len(telegram.requests) == 2


def test_an_idle_prompt_while_a_watchdog_runs_sends_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        with running_watchdog(env.state, tmp_path / "exited") as proc:
            assert run_main(env, ["hook"], capsys, payload("idle_prompt")) == (0, "", "")
            assert proc.poll() is None
        assert telegram.requests == []


def test_an_idle_prompt_with_no_watchdog_and_no_notice_sends_and_records(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        assert run_main(env, ["hook"], capsys, payload("idle_prompt")) == (0, "", "")
        texts = [sent(r.body) for r in telegram.requests]
    assert texts == [f"<b>app: waits for you</b>\n\n{BODY}"]
    assert (env.state / "last-notice").exists()


def test_an_idle_prompt_is_sent_when_the_pid_file_names_a_process_that_is_no_watchdog(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        with fake_server() as telegram:
            env = make_env(tmp_path, telegram_api=telegram.url)
            env.state.mkdir(parents=True)
            (env.state / "watchdog.pid").write_text(f"{other.pid}\n", encoding="utf-8")
            assert run_main(env, ["hook"], capsys, payload("idle_prompt")) == (0, "", "")
            assert len(telegram.requests) == 1
    finally:
        other.kill()
        other.wait()


def test_no_hook_stops_the_watchdog_or_pauses_the_check(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram, fake_server() as checks:
        env = make_env(
            tmp_path,
            telegram_api=telegram.url,
            ping_url=f"{checks.url}/ping/{UUID}",
            api_key="k",
            checks_api=checks.url,
        )
        with running_watchdog(env.state, tmp_path / "exited") as proc:
            for kind in ("permission_prompt", "elicitation_dialog", None, "idle_prompt"):
                assert run_main(env, ["hook"], capsys, payload(kind)) == (0, "", "")
                assert proc.poll() is None
            assert not (tmp_path / "exited").exists()
        assert checks.requests == []
        assert len(telegram.requests) == 3


@pytest.mark.parametrize(("age", "sent_count"), [(899, 0), (901, 1)])
def test_the_15_minute_boundary_of_the_idle_prompt(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], age: int, sent_count: int
) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        env.state.mkdir(parents=True)
        notice = env.state / "last-notice"
        notice.touch()
        then = time.time() - age
        os.utime(notice, (then, then))
        assert run_main(env, ["hook"], capsys, payload("idle_prompt")) == (0, "", "")
        assert len(telegram.requests) == sent_count


def test_a_settings_folder_that_is_a_file_is_not_silent(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    env = make_env(tmp_path, config=False)
    env.config.parent.parent.mkdir(parents=True)
    env.config.parent.write_text("in the way", encoding="utf-8")
    status, out, err = run_main(env, ["hook"], capsys, payload("permission_prompt"))
    assert (status, out) == (1, "")
    assert err == f"notify: {env.config} cannot be read: {os.strerror(errno.ENOTDIR)}\n"


def test_the_script_hook_reads_real_standard_input(tmp_path: Path) -> None:
    with fake_server() as telegram:
        env = make_env(tmp_path, telegram_api=telegram.url)
        done = subprocess.run(
            [sys.executable, str(SCRIPT), "hook"],
            input=payload("permission_prompt"),
            env={**os.environ, **env.environ},
            capture_output=True,
            text=True,
            timeout=60,
        )
        requests = list(telegram.requests)
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert [sent(r.body) for r in requests] == [f"<b>app: needs a permission</b>\n\n{BODY}"]


def test_a_failed_send_fails_the_hook_with_its_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as telegram:
        telegram.queue(500)
        env = make_env(tmp_path, telegram_api=telegram.url)
        status, out, err = run_main(env, ["hook"], capsys, payload("permission_prompt"))
    assert (status, out) == (1, "")
    assert err == "notify: the notice was not sent: Telegram answered HTTP 500\n"


@pytest.mark.parametrize("text", ["[1, 2]", '"text"', "7"])
def test_a_hook_input_that_is_not_an_object_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], text: str
) -> None:
    env = make_env(tmp_path, telegram_api="http://127.0.0.1:1")
    status, out, err = run_main(env, ["hook"], capsys, text)
    assert (status, out) == (1, "")
    assert err == "notify: the hook's input is not a JSON object\n"
