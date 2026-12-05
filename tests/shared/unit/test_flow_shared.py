"""The test of the workflow report's watched paths on the real map (ADR-23, ADR-37).

It reads the real ``STRUCTURE.md`` (records) with the map reader (tooling), so it lies in
``tests/shared`` (ADR-36 decision 6).
"""

from support.team_files import ROOT
from team_lib.repo_map import MAP_PATH, map_keys


def test_the_real_map_watches_the_check_scripts_at_g2() -> None:
    keys = map_keys((ROOT / MAP_PATH).read_text(encoding="utf-8"))
    watched = keys.get("watched at G2", ())
    assert watched
    assert set(keys.get("check scripts", ())) <= set(watched)
    assert "docs/team/" not in watched
