"""Helpers that build and run one QA scenario from its transcript text."""

import stat
import sys
from pathlib import Path

from qa_lib.model import Scenario
from qa_lib.runner import Result, run_scenarios
from qa_lib.transcript import parse_scenarios


def scenario(text: str) -> Scenario:
    """Parse ``text`` (the lines under a scenario heading) into its one scenario."""
    (parsed,) = parse_scenarios("## QA-001 T [x]\n" + text, "t.md")
    return parsed


def fake_command(path: Path, source: str) -> Path:
    """Write ``source`` (with ``{python}`` formatted in) to ``path`` as an executable."""
    path.write_text(source.format(python=sys.executable))
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


def run_one(text: str, tq: Path, tmp_path: Path, timeout: float = 20) -> Result:
    """Run the scenario in ``text`` against ``tq`` in ``tmp_path / "work"``."""
    (result,) = run_scenarios([scenario(text)], tq, tmp_path / "work", timeout)
    return result
