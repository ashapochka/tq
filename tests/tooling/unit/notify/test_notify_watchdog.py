"""The watchdog: finding the session, the loop and stopping it (D3, D5, D6, D10)."""

import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

from notify_lib.settings import NotifierError, load_settings
from notify_lib.watchdog import find_session, is_watchdog, stop_watchdog, watch_loop
from support.notifier_files import write_config
from support.notify_env import fast_clock, running_watchdog

WATCHDOG_SOURCE = Path(__file__).resolve().parents[4] / "scripts" / "notify_lib" / "watchdog.py"


def add_process(proc: Path, pid: int, name: str, parent: int) -> None:
    folder = proc / str(pid)
    folder.mkdir(parents=True)
    (folder / "comm").write_text(f"{name}\n", encoding="utf-8")
    (folder / "stat").write_text(f"{pid} ({name}) S {parent} 1 1 0 -1\n", encoding="utf-8")


def test_find_session_returns_the_nearest_claude_ancestor(tmp_path: Path) -> None:
    add_process(tmp_path, 1, "init", 0)
    add_process(tmp_path, 10, "claude", 1)
    add_process(tmp_path, 20, "claude", 10)
    add_process(tmp_path, 30, "bash", 20)
    add_process(tmp_path, 40, "python", 30)
    assert find_session(40, tmp_path) == 20


def test_find_session_does_not_count_the_start_pid(tmp_path: Path) -> None:
    add_process(tmp_path, 1, "init", 0)
    add_process(tmp_path, 10, "claude", 1)
    assert find_session(10, tmp_path) is None


def test_find_session_gives_none_when_no_ancestor_is_claude(tmp_path: Path) -> None:
    add_process(tmp_path, 1, "init", 0)
    add_process(tmp_path, 30, "bash", 1)
    add_process(tmp_path, 40, "python", 30)
    assert find_session(40, tmp_path) is None


def test_find_session_gives_none_at_an_unreadable_entry(tmp_path: Path) -> None:
    add_process(tmp_path, 30, "bash", 777)
    add_process(tmp_path, 40, "python", 30)
    assert find_session(40, tmp_path) is None


def test_find_session_gives_none_at_an_unparsable_entry(tmp_path: Path) -> None:
    add_process(tmp_path, 40, "python", 30)
    (tmp_path / "30").mkdir()
    (tmp_path / "30" / "stat").write_text("garbage\n", encoding="utf-8")
    (tmp_path / "30" / "comm").write_text("bash\n", encoding="utf-8")
    assert find_session(40, tmp_path) is None


class Loop:
    """One run of ``watch_loop`` with a fake clock; each sleep advances it."""

    def __init__(self, tmp_path: Path, flags: list[bool], idle_minutes: int = 60) -> None:
        path = write_config(
            tmp_path,
            ping_url="http://127.0.0.1:9/ping/u",
            extra_tables=f"[watch]\nperiod_seconds = 200\nidle_minutes = {idle_minutes}",
        )
        self.settings = load_settings(path)
        self.state = tmp_path / "state"
        self.state.mkdir()
        self.pid_file = self.state / "watchdog.pid"
        self.pid_file.write_text("123\n", encoding="utf-8")
        self.activity = self.state / "activity"
        self.activity.touch()
        os.utime(self.activity, (1000.0, 1000.0))
        self.clock = 1000.0
        self.flags = flags
        self.said: list[str] = []
        self.pings = 0
        self.sleeps: list[float] = []
        self.touch_after: set[int] = set()
        self.ping_errors: list[str] = []

    def alive(self, pid: int) -> bool:
        return self.flags.pop(0) if self.flags else False

    def ping(self) -> None:
        self.pings += 1
        if self.ping_errors:
            raise NotifierError(self.ping_errors.pop(0))

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.clock += seconds
        if len(self.sleeps) in self.touch_after:
            os.utime(self.activity, (self.clock, self.clock))

    def run(self) -> None:
        watch_loop(
            self.settings,
            self.state,
            4242,
            alive=self.alive,
            ping=self.ping,
            now=lambda: self.clock,
            sleep=self.sleep,
            say=self.said.append,
        )


def test_the_loop_pings_each_period_and_ends_with_the_session(tmp_path: Path) -> None:
    loop = Loop(tmp_path, [True, True, True, False])
    loop.run()
    assert loop.pings == 3
    assert loop.sleeps == [200, 200, 200]
    assert loop.said == ["the session ended; watchdog stopped"]
    assert not loop.pid_file.exists()


def test_the_loop_stops_pinging_after_idle_minutes_and_says_so_once(tmp_path: Path) -> None:
    loop = Loop(tmp_path, [True] * 5 + [False], idle_minutes=5)
    loop.run()
    assert loop.pings == 2
    idle = [line for line in loop.said if line.startswith("no activity for ")]
    assert len(idle) == 1
    assert idle[0].endswith(" min; not pinging")
    assert loop.said[-1] == "the session ended; watchdog stopped"


def test_the_loop_pings_again_after_new_activity_and_says_so_once(tmp_path: Path) -> None:
    loop = Loop(tmp_path, [True, True, True, True, False], idle_minutes=5)
    loop.touch_after = {3}
    loop.run()
    assert loop.pings == 3
    assert len(loop.said) == 3
    assert loop.said[0].startswith("no activity for ")
    assert loop.said[1:] == ["activity again; pinging", "the session ended; watchdog stopped"]


def test_a_failed_ping_is_said_and_the_loop_goes_on(tmp_path: Path) -> None:
    loop = Loop(tmp_path, [True, True, False])
    loop.ping_errors = ["boom"]
    loop.run()
    assert loop.pings == 2
    assert loop.said == ["notify: the ping failed: boom", "the session ended; watchdog stopped"]


def test_with_the_session_gone_the_loop_returns_without_a_ping(tmp_path: Path) -> None:
    loop = Loop(tmp_path, [False])
    loop.run()
    assert loop.pings == 0
    assert loop.said == ["the session ended; watchdog stopped"]
    assert not loop.pid_file.exists()


def test_stop_watchdog_signals_waits_for_and_returns_a_live_pid(tmp_path: Path) -> None:
    marker = tmp_path / "exited"
    with running_watchdog(tmp_path / "state", marker) as proc:
        assert stop_watchdog(tmp_path / "state") == proc.pid
        assert marker.exists()
        assert proc.wait(timeout=5) == 0


@pytest.mark.parametrize(
    ("age", "pings"),
    [(300, 1), (301, 0)],
)
def test_the_idle_limit_boundary_is_exactly_idle_minutes_times_60(
    tmp_path: Path, age: int, pings: int
) -> None:
    loop = Loop(tmp_path, [True, False], idle_minutes=5)
    os.utime(loop.activity, (loop.clock - age, loop.clock - age))
    loop.run()
    assert loop.pings == pings


def write_cmdline(proc: Path, pid: int, *args: str) -> None:
    folder = proc / str(pid)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "cmdline").write_bytes(b"\0".join(a.encode() for a in args) + b"\0")


def test_is_watchdog_accepts_a_notify_script_run_with_watch(tmp_path: Path) -> None:
    write_cmdline(tmp_path, 5, "/usr/bin/python3", "/repo/scripts/notify.py", "watch")
    assert is_watchdog(5, tmp_path) is True


@pytest.mark.parametrize(
    "args",
    [
        ("sleep", "100"),
        ("python3", "/repo/scripts/notify.py", "hook"),
        ("python3", "/repo/scripts/other.py", "watch"),
        ("python3", "/repo/scripts/notify.py.bak", "watch"),
    ],
)
def test_is_watchdog_refuses_another_command_line(tmp_path: Path, args: tuple[str, ...]) -> None:
    write_cmdline(tmp_path, 5, *args)
    assert is_watchdog(5, tmp_path) is False


def test_is_watchdog_is_false_for_a_missing_or_unreadable_entry(tmp_path: Path) -> None:
    assert is_watchdog(5, tmp_path) is False
    (tmp_path / "6" / "cmdline").mkdir(parents=True)
    assert is_watchdog(6, tmp_path) is False


def test_stop_watchdog_leaves_a_live_process_that_is_not_a_watchdog_alone(tmp_path: Path) -> None:
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        state = tmp_path / "state"
        state.mkdir()
        (state / "watchdog.pid").write_text(f"{other.pid}\n", encoding="utf-8")
        assert stop_watchdog(state) is None
        assert not (state / "watchdog.pid").exists()
        assert other.poll() is None
    finally:
        other.kill()
        other.wait()


def test_stop_watchdog_refuses_a_pid_that_does_not_stop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with running_watchdog(tmp_path / "state", tmp_path / "exited", ignore_term=True) as proc:
        fast_clock(monkeypatch)
        with pytest.raises(NotifierError) as error:
            stop_watchdog(tmp_path / "state")
        assert str(error.value) == f"watchdog {proc.pid} did not stop within 15 seconds"


def test_stop_watchdog_removes_a_stale_file_and_gives_none(tmp_path: Path) -> None:
    done = subprocess.Popen([sys.executable, "-c", "pass"])
    done.wait()
    state = tmp_path / "state"
    state.mkdir()
    (state / "watchdog.pid").write_text(f"{done.pid}\n", encoding="utf-8")
    assert stop_watchdog(state) is None
    assert not (state / "watchdog.pid").exists()


def test_stop_watchdog_with_no_file_gives_none(tmp_path: Path) -> None:
    assert stop_watchdog(tmp_path) is None


def refers_to_pause(source: str) -> bool:
    """Whether the syntax tree names ``pause`` as a name, an attribute, an import or a call."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Name) and node.id == "pause":
            return True
        if isinstance(node, ast.Attribute) and node.attr == "pause":
            return True
        if isinstance(node, ast.alias) and node.name.split(".")[-1] == "pause":
            return True
        if isinstance(node, ast.FunctionDef) and node.name == "pause":
            return True
    return False


@pytest.mark.parametrize(
    "sample",
    [
        "from notify_lib.heartbeat import pause\n",
        "import notify_lib.heartbeat as h\nh.pause(1)\n",
        "def pause():\n    pass\n",
        "pause(settings)\n",
    ],
)
def test_the_pause_check_finds_a_sample_that_refers_to_it(sample: str) -> None:
    assert refers_to_pause(sample)


def test_the_pause_check_passes_a_sample_that_does_not() -> None:
    assert not refers_to_pause("import os\nos.kill(1, 0)\n")


def test_fitness_1_the_watchdog_module_never_refers_to_pause() -> None:
    assert not refers_to_pause(WATCHDOG_SOURCE.read_text(encoding="utf-8"))
