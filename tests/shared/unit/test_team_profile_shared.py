"""The team profile against the repository: the paths and scripts it names exist.

The checker is in ``tests/support/profile_checks.py``; its samples are in
``tests/records/unit/test_team_profile.py``.
"""

from support.profile_checks import profile_problems, profile_text, watched_paths
from support.team_files import ROOT


def test_the_profile_is_complete_and_true() -> None:
    assert profile_problems(profile_text(), ROOT) == []


def test_the_profile_lists_the_paths_watched_at_g2() -> None:
    paths = watched_paths(profile_text())
    assert {
        "tests/shared/unit/test_architecture.py",
        "tests/tooling/unit/test_maker_lanes.py",
        "tests/records/unit/test_team_docs.py",
        "tests/records/unit/test_team_profile.py",
        "tests/tooling/unit/test_review_diff.py",
        "scripts/review_diff.py",
        "scripts/agent_costs.py",
        "scripts/team_lib/",
    } <= set(paths)
    assert [p for p in paths if not (ROOT / p).exists()] == []
