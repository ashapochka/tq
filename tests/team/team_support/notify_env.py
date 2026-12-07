"""A pinned environment and a stand-in watchdog process for the notifier's command-line tests."""

import io
import json
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

import notify
from team_support.fake_http import Recorded
from team_support.fake_powershell import install_fake_powershell
from team_support.notifier_files import write_config

SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "team" / "notify.py"
UUID = "11111111-2222-3333-4444-555555555555"

_STAND_IN = """
import os, signal, sys, time

marker, ignore = sys.argv[2], sys.argv[3] == "ignore"


def stop(signum, frame):
    if ignore:
        return
    time.sleep(0.3)
    open(marker, "w").close()
    os._exit(0)


signal.signal(signal.SIGTERM, stop)
print("ready", flush=True)
while True:
    time.sleep(0.05)
"""


@dataclass
class Env:
    """The pinned environment of one test and the paths inside it."""

    environ: dict[str, str]
    config: Path
    state: Path
    ps_log: Path


def make_env(
    tmp_path: Path, *, powershell: bool = True, config: bool = True, **settings: Any
) -> Env:
    """Pin HOME and the XDG folders to ``tmp_path``; PATH holds only the fake powershell.

    ``settings`` go to ``write_config``; ``config=False`` writes no settings file.
    """
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    tools = tmp_path / "tools"
    tools.mkdir(exist_ok=True)
    log = tmp_path / "powershell.log"
    if powershell:
        install_fake_powershell(tools, log)
    environ = {
        "HOME": str(home),
        "XDG_CONFIG_HOME": str(tmp_path / "config"),
        "XDG_STATE_HOME": str(tmp_path / "state"),
        "PATH": str(tools),
    }
    folder = tmp_path / "config" / "agent-team"
    if config:
        write_config(folder, **settings)
    return Env(environ, folder / "notifier.toml", tmp_path / "state" / "agent-team", log)


class RecordedList(list[Recorded]):
    """A request log that notes, at each request, whether ``marker`` already exists."""

    def __init__(self, marker: Path) -> None:
        super().__init__()
        self.marker = marker
        self.marker_seen: list[bool] = []

    def append(self, request: Recorded) -> None:
        self.marker_seen.append(self.marker.exists())
        super().append(request)


def run_main(
    env: Env, argv: list[str], capsys: pytest.CaptureFixture[str], stdin: str = ""
) -> tuple[int, str, str]:
    """Run ``notify.main`` in this process; return its status, standard output and error."""
    status = notify.main(argv, env.environ, io.StringIO(stdin))
    out, err = capsys.readouterr()
    return status, out, err


def fast_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make ``time.sleep`` advance ``time.monotonic`` and ``time.time`` instead of waiting."""
    waited = [0.0]
    real_monotonic, real_time = time.monotonic, time.time
    monkeypatch.setattr(time, "sleep", lambda s: waited.__setitem__(0, waited[0] + s))
    monkeypatch.setattr(time, "monotonic", lambda: real_monotonic() + waited[0])
    monkeypatch.setattr(time, "time", lambda: real_time() + waited[0])


def sent_text(request_body: bytes) -> str:
    """The ``text`` of a recorded Telegram request."""
    return str(json.loads(request_body)["text"])


@contextmanager
def running_watchdog(
    state: Path, marker: Path, *, ignore_term: bool = False
) -> Iterator[subprocess.Popen[str]]:
    """A live process named in ``watchdog.pid`` that ``is_watchdog`` accepts.

    Its command line holds ``.../notify.py`` and ``watch``.

    On ``SIGTERM`` it waits 0.3 s, creates ``marker`` and exits; with ``ignore_term`` it
    never stops. A thread reaps it, so it is gone, not a zombie, once it has exited.
    """
    script = marker.parent / "stand-in" / "notify.py"
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text(_STAND_IN, encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, str(script), "watch", str(marker), "ignore" if ignore_term else "stop"],
        stdout=subprocess.PIPE,
        text=True,
    )
    assert proc.stdout is not None
    assert proc.stdout.readline().strip() == "ready"
    state.mkdir(parents=True, exist_ok=True)
    (state / "watchdog.pid").write_text(f"{proc.pid}\n", encoding="utf-8")
    reaper = threading.Thread(target=proc.wait, daemon=True)
    reaper.start()
    try:
        yield proc
    finally:
        proc.kill()
        reaper.join()
        proc.stdout.close()
