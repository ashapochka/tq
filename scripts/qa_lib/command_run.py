"""Run the commands of one scenario in its sandbox and compare what they print."""

from __future__ import annotations

import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from qa_lib.fake_powershell import take_toasts
from qa_lib.matching import match_lines
from qa_lib.model import Command, Scenario
from qa_lib.process import run_command
from qa_lib.sandbox import build_env


def run_commands(
    scenario: Scenario,
    tq: Path,
    root: Path,
    data: Path,
    timeout: float,
    outputs: list[list[str]],
    detail: list[str],
) -> str | None:
    """Run the commands in order, grouping parallel ones; return the first problem or None.

    ``outputs`` and ``detail`` are filled as the commands run (see ``_run_checked``).
    """
    for group in _groups(scenario.commands):
        if group[0].parallel:
            problem = _run_group(group, tq, root, data, timeout, outputs)
        else:
            problem = _run_checked(group[0], tq, root, data, timeout, outputs, detail)
        if problem:
            return problem
    return None


def _groups(commands: list[Command]) -> list[list[Command]]:
    """Group consecutive parallel commands together; every other command is a group of one."""
    groups: list[list[Command]] = []
    for command in commands:
        if command.parallel and groups and groups[-1][0].parallel:
            groups[-1].append(command)
        else:
            groups.append([command])
    return groups


def _run_group(
    group: list[Command],
    tq: Path,
    root: Path,
    data: Path,
    timeout: float,
    outputs: list[list[str]],
) -> str | None:
    """Run commands at the same time; each must finish with its expected exit status."""

    def run(command: Command) -> tuple[int, list[str], list[str]]:
        env = build_env(root, data, command.env, command.clock_offset, command.clock_at)
        return run_command(command, tq, env, root, data, timeout)

    try:
        with ThreadPoolExecutor(max_workers=len(group)) as pool:
            finished = list(pool.map(run, group))
    except subprocess.TimeoutExpired:
        return f"a parallel command timed out after {timeout:g}s"
    take_toasts(root / "bin")  # drop them, so they are not charged to the next command
    for command, (code, out, _) in zip(group, finished, strict=True):
        outputs.append(out)
        if command.exit_code is not None and code != command.exit_code:
            where = f"`{command.text}` (line {command.line})"
            return f"{where}: exit status {code}, expected {command.exit_code}"
    return None


def _indented(lines: list[str]) -> list[str]:
    """Indent each line for the report; a side with no lines shows ``(none)``."""
    return [f"    {line}" for line in lines] or ["    (none)"]


def _run_checked(
    command: Command,
    tq: Path,
    root: Path,
    data: Path,
    timeout: float,
    outputs: list[list[str]],
    detail: list[str],
) -> str | None:
    """Run one command; compare its output, error output, toast and exit status.

    When an output check fails, ``detail`` gets both sides' lines and the exit status.
    """
    where = f"`{command.text}` (line {command.line})"
    env = build_env(root, data, command.env, command.clock_offset, command.clock_at)
    try:
        code, out, err = run_command(command, tq, env, root, data, timeout)
    except subprocess.TimeoutExpired:
        return f"{where}: timed out after {timeout:g}s"
    outputs.append(out)
    toast = take_toasts(root / "bin")
    for label, expected, actual in (
        ("stdout", command.expected_out, out),
        ("stderr", command.expected_err, err),
        ("toast", command.expected_toast, toast),
    ):
        mismatch = match_lines(expected, actual)
        if mismatch:
            detail.extend(
                [
                    f"  expected {label}:",
                    *_indented(expected),
                    f"  got {label}:",
                    *_indented(actual),
                    f"  exit status: {code}",
                ]
            )
            return f"{where}: {label}: {mismatch}"
    if command.exit_code is not None and code != command.exit_code:
        return f"{where}: exit status {code}, expected {command.exit_code}"
    return None
