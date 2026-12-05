"""``STRUCTURE.md`` against the whole repository, and the team's files against the map.

The map is complete and true, its keys are sound (FT-1), the core cites only its keys and
never the profile's Paths (FT-2), the profile has its seven sections and every repository
path it names is a map entry (ADR-37). The checkers are in ``tests/support/structure_checks.py``,
``tests/support/map_key_checks.py`` and ``tests/support/profile_checks.py``; their samples are in
``tests/records/unit/test_structure_map.py``, ``tests/records/unit/test_team_profile.py`` and
``tests/tooling/unit/team/test_structure_keys.py``.
"""

from pathlib import Path

from support.map_key_checks import citation_problems, entry_paths, key_problems, key_table
from support.profile_checks import PROFILE_SECTIONS, profile_problems, profile_text, sections
from support.structure_checks import named_paths, structure_problems, tracked_paths
from support.team_files import AGENTS, ROOT
from team_lib.repo_map import map_keys

MAP = ROOT / "STRUCTURE.md"
SKILLS = ROOT / ".claude" / "skills"
LESSONS = ROOT / "docs" / "team" / "lessons.md"

# The key table of the design (D2): 46 keys and their counts.
EXPECTED_KEYS = {
    "source": "one",
    "scripts": "one",
    "build files": "many",
    "draft files": "many",
    "guard scripts": "many",
    "check scripts": "many",
    "user-visible text": "many",
    "tests": "one",
    "architecture tests": "one",
    "user docs and package tree": "one",
    "project instructions": "one",
    "conventions": "one",
    "testing conventions": "one",
    "spec-authoring rules": "one",
    "decision format": "one",
    "specs": "one",
    "spec-review accepted list": "one",
    "spec-review reports and calibration key": "one",
    "changes in progress": "one",
    "archived changes": "one",
    "backlog": "one",
    "work plan": "one",
    "decisions": "one",
    "decision index": "one",
    "quality drivers": "one",
    "architecture health log": "one",
    "risk register": "one",
    "QA folder": "one",
    "QA scenarios": "one",
    "defect log": "one",
    "QA run log": "one",
    "QA format": "one",
    "QA charters and corner-case classes": "one",
    "QA areas": "one",
    "QA scratch space": "one",
    "team folder": "one",
    "cost ledger": "one",
    "work records": "one",
    "estimates record": "one",
    "retro log": "one",
    "KPI record": "one",
    "defects record": "one",
    "time records": "many",
    "suite times": "many",
    "notebooks": "one",
    "notebook test fixtures": "many",
    "kernel tests": "many",
    "watched at G2": "many",
}


def map_text() -> str:
    return MAP.read_text(encoding="utf-8")


def test_the_repository_map_is_complete_and_true() -> None:
    assert structure_problems(map_text(), tracked_paths(ROOT), ROOT) == []


# --- FT-1: the map's keys ---------------------------------------------------------


def test_the_key_table_has_the_keys_and_counts_of_the_design() -> None:
    assert key_table(map_text()) == EXPECTED_KEYS


def test_the_map_keys_are_sound() -> None:
    assert key_problems(map_text(), ROOT) == []


def test_the_kernel_tests_key_names_every_notebook_kernel_test() -> None:
    # Mutation: delete the kernel-tests tag of one test_run_notebooks*.py entry in
    # STRUCTURE.md; the key then lacks that file and this test fails.
    expected = {"tests/tooling/unit/test_notebooks.py"} | {
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "tests" / "tooling" / "unit" / "team").glob("test_run_notebooks*.py")
    }
    assert {p.rstrip("/") for p in map_keys(map_text())["kernel tests"]} == expected


# --- FT-2: the core cites the map ---------------------------------------------------


def core_files() -> dict[str, str]:
    agents = {f"agent {p.stem}": p.read_text(encoding="utf-8") for p in sorted(AGENTS.glob("*.md"))}
    skills = {
        f"skill {p.parent.name}": p.read_text(encoding="utf-8")
        for p in sorted(SKILLS.glob("*/SKILL.md"))
    }
    return agents | skills | {"record lessons": LESSONS.read_text(encoding="utf-8")}


def test_the_core_files_are_found() -> None:
    names = core_files()
    assert any(n.startswith("agent ") for n in names)
    assert any(n.startswith("skill ") for n in names)
    assert "record lessons" in names


def test_every_core_file_cites_only_keys_of_the_map_and_never_the_profiles_paths() -> None:
    keys = set(map_keys(map_text()))
    problems = {
        name: found
        for name, text in core_files().items()
        if (found := citation_problems(text, keys))
    }
    assert problems == {}


# --- the profile ----------------------------------------------------------------------


def test_the_profile_is_complete_and_true() -> None:
    assert profile_problems(profile_text(), ROOT) == []


def test_the_profiles_own_map_citations_use_keys_of_the_map() -> None:
    # Mutation: write `(map: ghost)` in docs/team/profile.md.
    assert citation_problems(profile_text(), set(map_keys(map_text()))) == []


def test_the_profile_has_exactly_the_seven_sections() -> None:
    assert list(sections(profile_text())) == list(PROFILE_SECTIONS)
    assert "Paths" not in sections(profile_text())


def is_repository_file(value: str, root: Path) -> bool:
    """A named path that is a file of the repository, not a variable or a tool's folder."""
    return "$" not in value and not value.startswith(".venv") and (root / value).exists()


def test_every_repository_path_the_profile_names_is_an_entry_of_the_map() -> None:
    entries = entry_paths(map_text())
    named = {p for p in named_paths(profile_text()) if is_repository_file(p, ROOT)}
    assert named, "the profile names no repository path"
    assert sorted(named - entries) == []


# --- the minimum the team reads from the map -------------------------------------------


def test_the_map_lists_the_paths_watched_at_g2() -> None:
    paths = map_keys(map_text()).get("watched at G2", ())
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


def test_the_map_has_the_risk_register_and_the_estimates_record() -> None:
    keys = map_keys(map_text())
    assert keys.get("risk register") == ("docs/architecture/risks.md",)
    assert keys.get("estimates record") == ("docs/team/estimates.md",)
