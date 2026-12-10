"""Run scenarios and report: each one in its own sandbox, with known defects handled."""

from __future__ import annotations

import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from qa_lib.command_run import run_commands
from qa_lib.locations import SandboxError
from qa_lib.model import Scenario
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
    detail: list[str] = field(default_factory=list)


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
    detail: list[str] = []
    try:
        data = data_home(root, scenario)
        add_fake_powershell(root, scenario)
        prepare(scenario, data, tq, build_env(root, data, scenario.env))
        problem = run_commands(scenario, tq, root, data, timeout, outputs, detail)
        problem = problem or created_under_mnt(scenario, data)
    except SandboxError as error:
        problem = str(error)
    finally:
        destroy(root)
    return _result(scenario, problem, outputs, detail)


def _result(
    scenario: Scenario, problem: str | None, outputs: list[list[str]], detail: list[str]
) -> Result:
    """Turn ``problem`` (None when everything matched) and ``@known`` into a status."""
    where = f"{scenario.id} {scenario.title}"
    if scenario.known is None:
        status, message = ("PASS", "") if problem is None else ("FAIL", f"{where}: {problem}")
    elif problem is None:
        status = "FIXED?"
        message = f"{where}: passes now; remove @known {scenario.known} and mark the defect fixed"
    else:
        status, message = "KNOWN", f"{where}: fails as known defect {scenario.known}: {problem}"
    return Result(scenario.id, scenario.title, status, message, outputs, detail)


def summarize(results: list[Result], seconds: float) -> tuple[str, int]:
    """Describe a run and give its exit code: 1 if anything failed or a known defect was fixed.

    Args:
        results: How each scenario went.
        seconds: How long the run took; the last line shows it rounded to whole seconds.

    Returns:
        The report text and the exit code.
    """
    count = {
        status: sum(1 for r in results if r.status == status)
        for status in ("PASS", "KNOWN", "FAIL", "FIXED?")
    }
    lines: list[str] = []
    for r in results:
        if r.status in ("FAIL", "FIXED?", "KNOWN"):
            lines.append(r.message)
        if r.status == "FAIL":
            lines.extend(r.detail)
    lines.append(
        f"{len(results)} scenarios: {count['PASS']} passed, {count['KNOWN']} known, "
        f"{count['FAIL']} failed, {count['FIXED?']} fixed? in {round(seconds)} s"
    )
    return "\n".join(lines), 1 if count["FAIL"] or count["FIXED?"] else 0
