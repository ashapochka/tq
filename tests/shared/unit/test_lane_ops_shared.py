"""The test of the ops lane's extras that reads the profile (ADR-31; area rule, ADR-36 decision 6).

Split from ``tests/tooling/unit/test_lane_ops.py``: it compares ``CHECK_INPUTS`` (tooling) with
the profile's Paths (records), so it lies in ``tests/shared``.
"""

import re

from lane_ops import CHECK_INPUTS
from support.team_files import ROOT

PROFILE = ROOT / "docs" / "team" / "profile.md"
CHECK_LINE = re.compile(r"^- check scripts \([^)]*\): (?P<paths>.+)$", re.MULTILINE)


def test_check_inputs_are_the_profiles_check_scripts_then_the_build_files() -> None:
    match = CHECK_LINE.search(PROFILE.read_text(encoding="utf-8"))
    assert match, "the profile's Paths has no `check scripts (...)` line"
    listed = tuple(re.findall(r"`([^`]+)`", match["paths"]))
    assert len(listed) == 9
    assert (*listed, "pyproject.toml", "uv.lock") == CHECK_INPUTS
