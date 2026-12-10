"""The plumbing the code metrics' measuring modules share (ADR-44, design D10).

Running a tool with a timeout, the refusal type and the tools' versions: used by
``code_metrics`` (radon), ``metrics_coverage`` (coverage.py), ``metrics_backfill`` and the
command (git).
"""

import importlib.metadata
import platform
import subprocess
from collections.abc import Sequence
from pathlib import Path

TOOL_TIMEOUT = 300


class MetricsError(Exception):
    """A refusal; the message is the text printed after ``code_metrics: ``."""


def _first_line(text: str) -> str | None:
    """The first line of ``text`` that is not blank, or None."""
    return next((line for line in text.splitlines() if line.strip()), None)


def run_tool(name: str, command: Sequence[str], root: Path) -> str:
    """Run ``command`` in ``root`` and return its standard output.

    Raises:
        MetricsError: the command fails or times out; ``<name> failed: `` and the first
            line of its standard error, else of its standard output (coverage.py prints
            its errors there), else ``exit status <n>``.
    """
    try:
        done = subprocess.run(
            list(command),
            cwd=root,
            capture_output=True,
            text=True,
            timeout=TOOL_TIMEOUT,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise MetricsError(f"{name} failed: no answer after {TOOL_TIMEOUT} s") from None
    if done.returncode != 0:
        reason = _first_line(done.stderr) or _first_line(done.stdout)
        raise MetricsError(f"{name} failed: {reason or f'exit status {done.returncode}'}")
    return done.stdout


def tool_versions() -> tuple[str, str, str]:
    """The Python, radon and coverage versions of this environment, in that order."""
    return (
        platform.python_version(),
        importlib.metadata.version("radon"),
        importlib.metadata.version("coverage"),
    )
