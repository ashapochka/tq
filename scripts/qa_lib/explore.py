"""Exploration mode: run a scratch scenario in a sandbox and show what happened, unjudged."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from qa_lib.fake_powershell import take_toasts
from qa_lib.locations import SandboxError
from qa_lib.model import Command, Scenario
from qa_lib.process import run_command
from qa_lib.sandbox import (
    add_fake_powershell,
    build_env,
    check_location,
    created_under_mnt,
    data_home,
    destroy,
    prepare,
)


def explore(scenario: Scenario, tq: Path, workdir: Path, timeout: float) -> list[str]:
    """Run a scenario's commands and describe the actual results, with no assertions.

    Returns:
        Lines to print: each command, what it printed, and its exit status; a problem with
        a command or with the data location is shown in square brackets.
    """
    check_location(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(dir=workdir))
    lines = [f"## {scenario.id} {scenario.title}"]
    try:
        data = data_home(root, scenario)
        add_fake_powershell(root, scenario)
        prepare(scenario, data, tq, build_env(root, data, scenario.env))
        for command in scenario.commands:
            lines.append(f"$ {command.text}")
            lines += _show(command, tq, root, data, timeout)
        problem = created_under_mnt(scenario, data)
        if problem:
            lines.append(f"[{problem}]")
    finally:
        destroy(root)
    return lines


def _show(command: Command, tq: Path, root: Path, data: Path, timeout: float) -> list[str]:
    """Run one command and describe what came of it."""
    try:
        env = build_env(root, data, command.env, command.clock_offset, command.clock_at)
        code, out, err = run_command(command, tq, env, root, data, timeout)
    except subprocess.TimeoutExpired:
        return [f"[timed out after {timeout:g}s]"]
    except SandboxError as error:
        return [f"[{error}]"]
    toast = (f"~ {line}" for line in take_toasts(root / "bin"))
    return [*out, *(f"! {line}" for line in err), *toast, f"[exit {code}]"]
