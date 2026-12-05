"""The test of the agents' denied-command tables that reads the agent files (ADR-19; area rule).

Split from ``tests/tooling/unit/test_maker_commands.py``: it runs the real guard (tooling) on the
tables of the real agent files (records), so it lies in ``tests/shared``. The checker is in
``tests/support/command_tables.py``, shared with the staying tests.
"""

import re

import pytest

from support.command_tables import command_table_problems
from support.team_files import AGENTS


@pytest.mark.parametrize(
    "agent", ["test-engineer", "software-engineer", "devops-engineer", "qa-engineer"]
)
def test_the_agent_file_table_matches_the_guard(agent: str) -> None:
    text = (AGENTS / f"{agent}.md").read_text(encoding="utf-8")
    # The hook command is a YAML double-quoted string, so its inner quotes appear as \" in
    # the file: ...claude_guard.py\" test-bash
    mode = re.search(r'claude_guard\.py\\" (\S+-bash)', text)
    assert mode is not None
    assert command_table_problems(text, mode.group(1)) == []
