"""The test of the ops lane's extras that reads the map (ADR-31, ADR-37; area rule, ADR-36).

Split from ``tests/tooling/unit/test_lane_ops.py``: it compares ``CHECK_INPUTS`` (tooling) with
the repository map's keys (records), so it lies in ``tests/shared``.
"""

from lane_ops import CHECK_INPUTS
from support.team_files import ROOT
from team_lib.repo_map import MAP_PATH, map_keys


def test_check_inputs_are_the_maps_check_scripts_and_build_files() -> None:
    keys = map_keys((ROOT / MAP_PATH).read_text(encoding="utf-8"))
    checks = keys.get("check scripts", ())
    assert len(checks) == 14
    assert "scripts/secret_scan_files.py" in checks
    assert "scripts/core_path.py" in checks
    assert "scripts/core_path.py" in CHECK_INPUTS
    for name in ("__init__.py", "repo_map.py"):
        assert f"scripts/team/team_lib/{name}" in checks
        assert f"scripts/team/team_lib/{name}" in CHECK_INPUTS
    assert sorted(path for path in CHECK_INPUTS if path.startswith("scripts/team/")) == [
        "scripts/team/team_lib/__init__.py",
        "scripts/team/team_lib/repo_map.py",
    ]
    assert set(CHECK_INPUTS) == {*checks, *keys.get("build files", ())}
