"""The real core files against the real profile's project terms (ADR-17, ADR-38 rule 6).

The term check reads every core file the map's ``team core`` key carries (the agents, the
skills, the roster, the prices, the KPI record, the lessons and estimates records). Its helpers
are in ``tests/support/profile_checks.py`` and its samples in
``tests/records/unit/test_team_profile.py``.
"""

from support.map_key_checks import core_files
from support.profile_checks import profile_text, project_terms, term_problems
from support.team_files import ROOT
from team_lib.repo_map import map_keys

MAP = ROOT / "STRUCTURE.md"


def core_names() -> list[str]:
    keys = map_keys(MAP.read_text(encoding="utf-8"))
    return [p.relative_to(ROOT).as_posix() for p in core_files(keys, ROOT)]


def test_the_profile_declares_project_terms() -> None:
    assert {"tq"} <= project_terms(profile_text())


def test_the_term_check_reads_every_kind_of_core_file() -> None:
    names = core_names()
    assert "docs/team/lessons.md" in names
    assert "docs/team/estimates.md" in names
    assert "docs/team/prices.json" in names
    assert any(n.startswith(".claude/agents/") for n in names)
    assert any(n.startswith(".claude/skills/") for n in names)


def test_the_core_names_no_project_term() -> None:
    terms = project_terms(profile_text())
    assert core_names(), "the map's team core key carries no file"
    problems = [
        problem
        for name in core_names()
        for problem in term_problems(name, (ROOT / name).read_text(encoding="utf-8"), terms)
    ]
    assert problems == []
