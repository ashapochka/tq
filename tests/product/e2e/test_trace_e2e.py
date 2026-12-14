"""End-to-end: the installed ``tq`` with ``TQ_TRACE=1`` writes its trace in the state home."""

import json
import stat
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

from support.configuration import configured_settings

Run = Callable[..., subprocess.CompletedProcess[str]]
SETTINGS = configured_settings()


def test_a_success_and_a_refusal_each_write_one_line(
    tq: Run, tq_env: dict[str, str], data_home: Path
) -> None:
    """Rules out: no line from the installed command, a refusal without its message, a wrong
    real clock, a file that others can read, the real state home instead of the pinned one."""
    env = {**tq_env, "TQ_TRACE": "1"}
    before = datetime.now(UTC)
    assert tq("add", "call the dentist", env=env).returncode == 0
    refused = tq("done", "99", env=env)
    assert (refused.returncode, refused.stderr) == (1, "tq: There is no task #99.\n")

    path = Path(env["XDG_STATE_HOME"]) / SETTINGS.data_directory / "trace.jsonl"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    added, done = (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines())

    assert (added["cmd"], added["words"], added["exit"]) == ("add", 1, 0)
    assert "error" not in added
    assert "dentist" not in json.dumps(added)
    assert (done["cmd"], done["ids"], done["exit"]) == ("done", [99], 1)
    assert done["error"] == {"kind": "UnknownTaskError", "message": "There is no task #99."}
    assert added["run"] != done["run"]
    assert added["data"] == done["data"] == str(data_home / SETTINGS.data_directory)
    moment = datetime.strptime(added["ts"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=UTC)
    assert before - timedelta(seconds=1) <= moment <= datetime.now(UTC) + timedelta(seconds=1)


def test_the_trace_warning_comes_after_the_standard_output_of_the_command(
    tq_executable: Path, tq_env: dict[str, str], tmp_path: Path
) -> None:
    """Rules out: the warning written before the command's output, or a nonzero exit."""
    missing = tmp_path / "no-such-folder" / "trace.jsonl"
    env = {**tq_env, "TQ_TRACE": str(missing)}
    result = subprocess.run(
        [str(tq_executable), "add", "milk"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    warning = (
        f"tq: warning: cannot write the trace file '{missing}': no such file or directory; "
        "the command itself is not affected."
    )
    lines = result.stdout.splitlines()
    assert result.returncode == 0
    assert lines[-1] == warning
    assert len(lines) == 2
    assert "milk" in lines[0]


def test_a_line_that_cannot_be_encoded_leaves_the_refusal_and_exit_status(
    tq: Run, tq_env: dict[str, str]
) -> None:
    """Rules out: a traceback from the trace, an exit status other than the refusal's 1, a
    missing warning, or a warning that gives no reason."""
    env = {**tq_env, "TQ_TRACE": "1"}
    result = tq("done", "9" * 5000, env=env)
    refusal, warning = result.stderr.splitlines()
    path = Path(env["XDG_STATE_HOME"]) / SETTINGS.data_directory / "trace.jsonl"
    assert result.returncode == 1
    assert refusal.startswith("tq: ")
    assert "Traceback" not in result.stderr
    assert warning == (
        f"tq: warning: cannot write the trace file '{path}': the line could not be encoded; "
        "the command itself is not affected."
    )


def test_without_tq_trace_the_installed_command_writes_no_trace(
    tq: Run, tq_env: dict[str, str]
) -> None:
    """Boundary guard: the pinned environment holds no TQ_TRACE, so no state folder appears."""
    assert tq("list").returncode == 0
    assert not Path(tq_env["XDG_STATE_HOME"]).exists()
