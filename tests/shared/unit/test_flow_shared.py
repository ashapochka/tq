"""The test of the workflow script that reads the profile (ADR-23; area rule, ADR-36 decision 6).

Split from ``tests/tooling/unit/test_flow.py``: it runs ``watched_paths`` (tooling) on the real
profile (records), so it lies in ``tests/shared``.
"""

from flow import watched_paths
from support.team_files import ROOT

PROFILE = ROOT / "docs" / "team" / "profile.md"


def test_watched_paths_reads_the_real_profile() -> None:
    paths = watched_paths(PROFILE.read_text(encoding="utf-8"))
    assert "tests/tooling/unit/test_guard_makers.py" in paths
    assert "scripts/review_diff.py" in paths
    assert "docs/team/" not in paths
