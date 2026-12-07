"""The real core files against the real profile's project terms (ADR-17, ADR-38 rule 6).

The term check reads every core file the map's ``team core`` key carries (the agents, the
skills, the roster, the prices, the KPI record, the lessons and estimates records). Its helpers
are in ``tests/support/profile_checks.py`` and its samples in
``tests/records/unit/test_team_profile.py``.
"""

from support.map_key_checks import core_files
from support.profile_checks import (
    SCRIPT,
    profile_text,
    project_terms,
    sections,
    term_problems,
)
from support.team_files import ROOT
from team_lib import kinds
from team_lib.repo_map import map_keys

MAP = ROOT / "STRUCTURE.md"


def core_keys() -> dict[str, tuple[str, ...]]:
    return map_keys(MAP.read_text(encoding="utf-8"))


def core_names() -> list[str]:
    return [p.relative_to(ROOT).as_posix() for p in core_files(core_keys(), ROOT)]


def test_the_profile_declares_project_terms() -> None:
    assert {"tq"} <= project_terms(profile_text())


def test_the_term_check_reads_every_kind_of_core_file() -> None:
    names = core_names()
    assert "docs/team/lessons.md" in names
    assert "docs/team/estimates.md" in names
    assert "docs/team/prices.json" in names
    assert any(n.startswith(".claude/agents/") for n in names)
    assert any(n.startswith(".claude/skills/") for n in names)


def test_the_term_check_reads_the_core_scripts_and_their_tests() -> None:
    # FT-E: `core_files` takes the `.py` files under the `team core` entries.
    names = core_names()
    assert any(n.startswith("scripts/team/") and n.endswith(".py") for n in names)
    assert any(n.startswith("tests/team/unit/") and n.endswith(".py") for n in names)
    assert not any("__pycache__" in n for n in names)


def test_the_terms_leave_out_the_core_scripts_and_keep_the_projects() -> None:
    terms = project_terms(profile_text(), core_keys())
    assert "agent_costs.py" not in terms
    assert "run_notebooks.py" not in terms
    assert "qa_run.py" in terms
    assert "run_gates.py" in terms


def test_the_core_names_no_project_term() -> None:
    terms = project_terms(profile_text(), core_keys())
    assert core_names(), "the map's team core key carries no file"
    problems = [
        problem
        for name in core_names()
        for problem in term_problems(name, (ROOT / name).read_text(encoding="utf-8"), terms)
    ]
    assert problems == []


# --- FT-F: the labels the command kinds read ------------------------------------------


def scripts_lines() -> dict[str, str]:
    """The real profile's Scripts lines by label (the text before the first colon)."""
    return {line.partition(":")[0]: line for line in sections(profile_text()).get("Scripts", [])}


def test_every_label_the_kinds_read_is_a_scripts_label_naming_an_existing_script() -> None:
    lines = scripts_lines()
    assert kinds.SCRIPT_LABELS, "kinds.py reads no label"
    for label in kinds.SCRIPT_LABELS:
        assert label in lines, f"the profile has no Scripts line labelled {label!r}"
        scripts = SCRIPT.findall(lines[label])
        assert scripts, f"the line labelled {label!r} names no script"
        assert (ROOT / scripts[0]).is_file(), f"{scripts[0]} does not exist"


def test_the_real_profile_gives_a_name_for_every_label_and_none_is_missing() -> None:
    names = kinds.script_names(profile_text())
    assert set(names) == set(kinds.SCRIPT_LABELS)
    assert kinds.missing_labels(names) == []
    assert all(name.endswith(".py") and "/" not in name for name in names.values())
