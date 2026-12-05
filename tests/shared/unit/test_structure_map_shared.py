"""``STRUCTURE.md`` against the whole repository: every tracked entry is mapped, no path is missing.

The checker is in ``tests/support/structure_checks.py``; its samples are in
``tests/records/unit/test_structure_map.py``.
"""

from support.structure_checks import structure_problems, tracked_paths
from support.team_files import ROOT

MAP = ROOT / "STRUCTURE.md"


def test_the_repository_map_is_complete_and_true() -> None:
    text = MAP.read_text(encoding="utf-8")
    assert structure_problems(text, tracked_paths(ROOT), ROOT) == []
