"""Exploration mode: run a scratch scenario in a sandbox and show what happened, unjudged."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from qa_lib.sandbox import build_env, check_location, destroy, prepare, run_command
from qa_lib.transcript import Scenario


def explore(scenario: Scenario, tq: Path, workdir: Path, timeout: float) -> list[str]:
    """Run a scenario's commands and describe the actual results, with no assertions.

    Returns:
        Lines to print: each command, what it printed, and its exit status.
    """
    check_location(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(dir=workdir))
    lines = [f"## {scenario.id} {scenario.title}"]
    try:
        env = build_env(root, scenario)
        prepare(scenario, root / "data", tq, env)
        for command in scenario.commands:
            lines.append(f"$ {command.text}")
            try:
                code, out, err = run_command(
                    command.text, tq, env, root, command.stdin, timeout, command.stdout_closed
                )
            except subprocess.TimeoutExpired:
                lines.append(f"[timed out after {timeout:g}s]")
                continue
            lines += out
            lines += [f"! {line}" for line in err]
            lines.append(f"[exit {code}]")
    finally:
        destroy(root)
    return lines
