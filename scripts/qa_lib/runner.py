"""Run scenarios and report: each one in its own sandbox, with known defects handled."""

from __future__ import annotations

import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from qa_lib.locations import SandboxError
from qa_lib.matching import match_lines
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


@dataclass
class Result:
    """How one scenario went: PASS, FAIL, KNOWN (fails as a logged defect) or FIXED?."""

    id: str
    title: str
    status: str
    message: str
    outputs: list[list[str]] = field(default_factory=list)


def run_scenarios(
    scenarios: list[Scenario], tq: Path, workdir: Path, timeout: float
) -> list[Result]:
    """Run scenarios one after another, each in a new sandbox under ``workdir``.

    Args:
        scenarios: What to run.
        tq: The command under test.
        workdir: Where the sandboxes are made. Must not be under the real home.
        timeout: Seconds allowed per command.

    Raises:
        SandboxError: If ``workdir`` is under the real home directory.
    """
    check_location(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    return [_run_one(scenario, tq, workdir, timeout) for scenario in scenarios]


def _run_one(scenario: Scenario, tq: Path, workdir: Path, timeout: float) -> Result:
    root = Path(tempfile.mkdtemp(dir=workdir))
    outputs: list[list[str]] = []
    try:
        data = data_home(root, scenario)
        add_fake_powershell(root, scenario)
        prepare(scenario, data, tq, build_env(root, data, scenario.env))
        problem = _run_commands(scenario, tq, root, data, timeout, outputs)
        problem = problem or created_under_mnt(scenario, data)
    except SandboxError as error:
        problem = str(error)
    finally:
        destroy(root)
    return _result(scenario, problem, outputs)


def _result(scenario: Scenario, problem: str | None, outputs: list[list[str]]) -> Result:
    """Turn ``problem`` (None when everything matched) and ``@known`` into a status."""
    where = f"{scenario.id} {scenario.title}"
    if scenario.known is None:
        status, message = ("PASS", "") if problem is None else ("FAIL", f"{where}: {problem}")
    elif problem is None:
        status = "FIXED?"
        message = f"{where}: passes now; remove @known {scenario.known} and mark the defect fixed"
    else:
        status, message = "KNOWN", f"{where}: fails as known defect {scenario.known}: {problem}"
    return Result(scenario.id, scenario.title, status, message, outputs)


def _run_commands(
    scenario: Scenario,
    tq: Path,
    root: Path,
    data: Path,
    timeout: float,
    outputs: list[list[str]],
) -> str | None:
    """Run the commands in order, grouping parallel ones; return the first problem or None."""
    for group in _groups(scenario.commands):
        if group[0].parallel:
            problem = _run_group(group, tq, root, data, timeout, outputs)
        else:
            problem = _run_checked(group[0], tq, root, data, timeout, outputs)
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
        env = build_env(root, data, command.env)
        return run_command(command, tq, env, root, data, timeout)

    try:
        with ThreadPoolExecutor(max_workers=len(group)) as pool:
            finished = list(pool.map(run, group))
    except subprocess.TimeoutExpired:
        return f"a parallel command timed out after {timeout:g}s"
    for command, (code, out, _) in zip(group, finished, strict=True):
        outputs.append(out)
        if command.exit_code is not None and code != command.exit_code:
            where = f"`{command.text}` (line {command.line})"
            return f"{where}: exit status {code}, expected {command.exit_code}"
    return None


def _run_checked(
    command: Command,
    tq: Path,
    root: Path,
    data: Path,
    timeout: float,
    outputs: list[list[str]],
) -> str | None:
    """Run one command and compare its output, error output and exit status."""
    where = f"`{command.text}` (line {command.line})"
    env = build_env(root, data, command.env)
    try:
        code, out, err = run_command(command, tq, env, root, data, timeout)
    except subprocess.TimeoutExpired:
        return f"{where}: timed out after {timeout:g}s"
    outputs.append(out)
    for label, expected, actual in (
        ("stdout", command.expected_out, out),
        ("stderr", command.expected_err, err),
    ):
        mismatch = match_lines(expected, actual)
        if mismatch:
            return f"{where}: {label}: {mismatch}"
    if command.exit_code is not None and code != command.exit_code:
        return f"{where}: exit status {code}, expected {command.exit_code}"
    return None


def summarize(results: list[Result]) -> tuple[str, int]:
    """Describe a run and give its exit code: 1 if anything failed or a known defect was fixed.

    Returns:
        The report text and the exit code.
    """
    count = {
        status: sum(1 for r in results if r.status == status)
        for status in ("PASS", "KNOWN", "FAIL", "FIXED?")
    }
    lines = [r.message for r in results if r.status in ("FAIL", "FIXED?", "KNOWN")]
    lines.append(
        f"{len(results)} scenarios: {count['PASS']} passed, {count['KNOWN']} known, "
        f"{count['FAIL']} failed, {count['FIXED?']} fixed?"
    )
    return "\n".join(lines), 1 if count["FAIL"] or count["FIXED?"] else 0
