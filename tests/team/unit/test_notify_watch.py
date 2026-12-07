"""``notify.py watch`` and ``stop`` (D3, D5, D6, D10)."""

import os
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

import pytest

from notify_lib import watchdog
from team_support.fake_http import fake_server
from team_support.notify_env import (
    SCRIPT,
    UUID,
    Env,
    RecordedList,
    make_env,
    run_main,
    running_watchdog,
)

LAUNCHER = """
import subprocess, sys

with open(sys.argv[3], "w") as out, open(sys.argv[4], "w") as err:
    command = [sys.argv[1], sys.argv[2], "watch"]
    sys.exit(subprocess.run(command, stdout=out, stderr=err).returncode)
"""


def finished_pid() -> int:
    done = subprocess.Popen([sys.executable, "-c", "pass"])
    done.wait()
    return done.pid


def fake_session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, session: int) -> None:
    """Make ``find_session`` walk a fake /proc where this process's parent is ``session``."""
    proc = tmp_path / "proc"
    for pid, name, parent in ((os.getpid(), "python", session), (session, "claude", 1)):
        (proc / str(pid)).mkdir(parents=True)
        (proc / str(pid) / "comm").write_text(f"{name}\n", encoding="utf-8")
        (proc / str(pid) / "stat").write_text(f"{pid} ({name}) S {parent} 1\n", encoding="utf-8")
    real = watchdog.find_session
    monkeypatch.setattr(watchdog, "find_session", lambda pid: real(pid, proc))


def test_watch_needs_a_ping_url(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    env = make_env(tmp_path)
    status, out, err = run_main(env, ["watch"], capsys)
    assert (status, out) == (1, "")
    assert err == f"notify: the heartbeat is not set up: {env.config} lacks healthchecks.ping_url\n"


def test_watch_needs_a_claude_session(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "proc").mkdir()
    real = watchdog.find_session
    monkeypatch.setattr(watchdog, "find_session", lambda pid: real(pid, tmp_path / "proc"))
    env = make_env(tmp_path, ping_url=f"http://127.0.0.1:1/ping/{UUID}")
    status, out, err = run_main(env, ["watch"], capsys)
    assert (status, out) == (1, "")
    assert err == "notify: no Claude Code session above this process\n"


def test_watch_ends_at_once_when_the_session_is_gone(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    session = finished_pid()
    fake_session(tmp_path, monkeypatch, session)
    with fake_server() as checks:
        env = make_env(tmp_path, ping_url=f"{checks.url}/ping/{UUID}")
        status, out, err = run_main(env, ["watch"], capsys)
        assert checks.requests == []
    lines = out.splitlines()
    assert (status, err) == (0, "")
    assert lines[0].startswith(f"watching session {session}; pinging every ")
    assert lines[1:] == ["the session ended; watchdog stopped"]
    assert not (env.state / "watchdog.pid").exists()
    assert (env.state / "activity").exists()


def test_watch_does_not_start_a_second_watchdog(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_session(tmp_path, monkeypatch, finished_pid())
    env = make_env(tmp_path, ping_url=f"http://127.0.0.1:1/ping/{UUID}")
    with running_watchdog(env.state, tmp_path / "exited") as proc:
        status, out, err = run_main(env, ["watch"], capsys)
        assert proc.poll() is None
        assert (env.state / "watchdog.pid").read_text(encoding="utf-8").strip() == str(proc.pid)
    assert (status, err) == (0, "")
    assert out == f"a watchdog already runs (pid {proc.pid})\n"


def wait_for(condition: Callable[[], bool], what: str) -> None:
    """Poll a callable until it is true, for at most 20 s."""
    deadline = time.monotonic() + 20
    while not condition():
        assert time.monotonic() < deadline, what
        time.sleep(0.02)


def test_a_real_watch_pings_and_ends_on_sigterm(tmp_path: Path) -> None:
    claude = tmp_path / "claude"
    claude.symlink_to(sys.executable)
    log = tmp_path / "watch.out"
    with fake_server() as checks:
        env: Env = make_env(
            tmp_path,
            ping_url=f"{checks.url}/ping/{UUID}",
            extra_tables="[watch]\nperiod_seconds = 0.05",
        )
        session = subprocess.Popen(
            [
                str(claude),
                "-c",
                LAUNCHER,
                sys.executable,
                str(SCRIPT),
                str(log),
                str(tmp_path / "watch.err"),
            ],
            env={**os.environ, **env.environ},
        )
        try:
            pid_file = env.state / "watchdog.pid"
            wait_for(lambda: pid_file.exists() and len(checks.requests) > 0, "no ping")
            os.kill(int(pid_file.read_text(encoding="utf-8")), signal.SIGTERM)
            assert session.wait(timeout=20) == 0
        finally:
            session.kill()
            session.wait()
        requests = list(checks.requests)
    assert (requests[0].method, requests[0].path) == ("GET", f"/ping/{UUID}")
    assert not pid_file.exists()
    first = log.read_text(encoding="utf-8").splitlines()[0]
    assert first.startswith(f"watching session {session.pid}; pinging every ")


def test_a_failed_ping_goes_to_standard_error_and_the_rest_to_standard_output(
    tmp_path: Path,
) -> None:
    claude = tmp_path / "claude"
    claude.symlink_to(sys.executable)
    out_log, err_log = tmp_path / "watch.out", tmp_path / "watch.err"
    env = make_env(
        tmp_path,
        ping_url=f"http://127.0.0.1:1/ping/{UUID}",
        extra_tables="[watch]\nperiod_seconds = 0.05",
    )
    session = subprocess.Popen(
        [str(claude), "-c", LAUNCHER, sys.executable, str(SCRIPT), str(out_log), str(err_log)],
        env={**os.environ, **env.environ},
    )
    try:
        pid_file = env.state / "watchdog.pid"
        wait_for(
            lambda: pid_file.exists() and "the ping failed" in err_log.read_text(encoding="utf-8"),
            "no failed ping on standard error",
        )
        os.kill(int(pid_file.read_text(encoding="utf-8")), signal.SIGTERM)
        assert session.wait(timeout=20) == 0
    finally:
        session.kill()
        session.wait()
    errors = err_log.read_text(encoding="utf-8").splitlines()
    assert errors
    assert all(line.startswith("notify: the ping failed: ") for line in errors)
    outputs = out_log.read_text(encoding="utf-8").splitlines()
    assert outputs[0].startswith("watching session ")
    assert not any(line.startswith("notify: ") for line in outputs)


def test_watch_starts_when_the_pid_file_names_a_process_that_is_no_watchdog(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_session(tmp_path, monkeypatch, finished_pid())
    env = make_env(tmp_path, ping_url=f"http://127.0.0.1:1/ping/{UUID}")
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        env.state.mkdir(parents=True)
        (env.state / "watchdog.pid").write_text(f"{other.pid}\n", encoding="utf-8")
        status, out, err = run_main(env, ["watch"], capsys)
        assert other.poll() is None
    finally:
        other.kill()
        other.wait()
    assert (status, err) == (0, "")
    assert "already runs" not in out
    assert out.splitlines()[0].startswith("watching session ")


def test_watch_removes_last_notice_when_it_starts(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_session(tmp_path, monkeypatch, finished_pid())
    env = make_env(tmp_path, ping_url=f"http://127.0.0.1:1/ping/{UUID}")
    env.state.mkdir(parents=True)
    (env.state / "last-notice").touch()
    status, out, _ = run_main(env, ["watch"], capsys)
    assert status == 0
    assert out.startswith("watching session ")
    assert not (env.state / "last-notice").exists()


def test_stop_with_a_running_watchdog_and_a_refused_settings_file_stops_it_first(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = tmp_path / "exited"
    env = make_env(tmp_path, mode=0o644)
    with running_watchdog(env.state, marker) as proc:
        status, out, err = run_main(env, ["stop"], capsys)
        pid = proc.pid
        assert marker.exists()
    reason = (
        f"{env.config} is refused: group or others have access to it (run: chmod 600 {env.config})"
    )
    assert status == 1
    assert out == f"watchdog {pid} stopped\n"
    assert err == f"notify: the check was not paused: {reason}\n"


def test_stop_without_a_watchdog_needs_no_settings_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    env = make_env(tmp_path, config=False)
    assert run_main(env, ["stop"], capsys) == (0, "no watchdog runs\n", "")


def test_stop_without_a_watchdog_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as checks:
        env = make_env(
            tmp_path, ping_url=f"{checks.url}/ping/{UUID}", api_key="k", checks_api=checks.url
        )
        assert run_main(env, ["stop"], capsys) == (0, "no watchdog runs\n", "")
        assert checks.requests == []


def test_fitness_3_stop_stops_the_watchdog_before_it_pauses_the_check(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = tmp_path / "exited"
    with fake_server() as checks:
        seen = RecordedList(marker)
        checks.requests = seen
        env = make_env(
            tmp_path, ping_url=f"{checks.url}/ping/{UUID}", api_key="k", checks_api=checks.url
        )
        with running_watchdog(env.state, marker) as proc:
            status, out, err = run_main(env, ["stop"], capsys)
            pid = proc.pid
    assert (status, err) == (0, "")
    assert out == f"watchdog {pid} stopped\ncheck paused\n"
    assert [(r.method, r.path) for r in seen] == [("POST", f"/api/v3/checks/{UUID}/pause")]
    assert seen.marker_seen == [True]


def test_stop_fails_when_the_check_cannot_be_paused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with fake_server() as checks:
        checks.queue(500)
        env = make_env(
            tmp_path, ping_url=f"{checks.url}/ping/{UUID}", api_key="k", checks_api=checks.url
        )
        with running_watchdog(env.state, tmp_path / "exited") as proc:
            status, out, err = run_main(env, ["stop"], capsys)
            pid = proc.pid
    assert status == 1
    assert out == f"watchdog {pid} stopped\n"
    assert err == "notify: the check was not paused: healthchecks.io answered HTTP 500\n"
