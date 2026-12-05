"""The test of the gate command that reads the profile (ADR-19; area rule, ADR-36 decision 6).

Split from ``tests/tooling/unit/test_run_gates.py``: it reads the gate command's ``GATES``
(tooling) and the profile's Gates (records), so it lies in ``tests/shared``.
"""

import re
import shlex

from run_gates import GATES
from support.team_files import ROOT

PROFILE = ROOT / "docs" / "team" / "profile.md"


def test_the_gates_equal_the_profile_gates_in_order() -> None:
    section = PROFILE.read_text(encoding="utf-8").split("## Gates", 1)[1].split("\n## ", 1)[0]
    commands = [
        tuple(shlex.split(match[1]))
        for line in section.splitlines()
        if (match := re.match(r"^- `([^`]+)`", line))
    ]
    assert [gate.argv for gate in GATES] == commands
    assert len(GATES) == 7
    assert GATES[0].argv == ("uv", "sync")
