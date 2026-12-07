"""The lessons record against the repository, with the project instructions read from the map.

Shared: it reads the team's records (area records) and imports the map reader from
``scripts/team/team_lib/`` (area team), ADR-36 decision 6. The checker is in
``tests/support/lessons_checks.py``; its samples are in
``tests/records/unit/test_team_docs.py``.
"""

from support.lessons_checks import LESSON_HEADING, last_retro_number, lessons_problems
from support.team_files import ROOT
from team_lib.repo_map import MAP_PATH, map_keys

TEAM = ROOT / "docs" / "team"
RUNS = ROOT / "records" / "team"


def test_the_lessons_record_is_valid_and_has_its_seed_entries() -> None:
    text = (TEAM / "lessons.md").read_text(encoding="utf-8")
    last = last_retro_number((RUNS / "retro-log.md").read_text(encoding="utf-8"))
    assert last >= 2
    found = map_keys((ROOT / MAP_PATH).read_text(encoding="utf-8")).get("project instructions")
    assert found, "the map names no project instructions"
    assert len(found) == 1
    assert lessons_problems(text, last, ROOT, instructions=found[0]) == []
    titles = [m[2] for line in text.splitlines() if (m := LESSON_HEADING.match(line))]
    assert "Start each change in a fresh Lead session" in titles
    assert len(titles) >= 19
