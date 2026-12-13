"""``STRUCTURE.md`` against the whole repository, and the team's files against the map.

The map is complete and true, its keys are sound (FT-1), the core cites only its keys and
never the profile's Paths (FT-2), the profile has its seven sections and every repository
path it names is a map entry (ADR-37). The checkers are in ``tests/support/structure_checks.py``,
``tests/support/map_key_checks.py`` and ``tests/support/profile_checks.py``; their samples are in
``tests/records/unit/test_structure_map.py``, ``tests/records/unit/test_team_profile.py`` and
``tests/tooling/unit/team/test_structure_keys.py``.
"""

import json
import re
import tomllib
from pathlib import Path

import agent_args
import core_path
import guard_moves
from support.map_key_checks import (
    citation_problems,
    code_path_problems,
    core_files,
    core_path_problems,
    domain_apart_problems,
    domain_form_problems,
    domain_loader_problems,
    domain_name_problems,
    entry_paths,
    key_problems,
    key_table,
    names_run_records,
    path_checked,
)
from support.profile_checks import PROFILE_SECTIONS, profile_problems, profile_text, sections
from support.structure_checks import named_paths, structure_problems, tracked_paths
from support.team_files import ROOT
from team_lib import records
from team_lib.repo_map import map_keys
from team_support.git_repo import git

MAP = ROOT / "STRUCTURE.md"

# The key table of the design (D2) and its counts.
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
    "security reviews": "one",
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
    "run records": "one",
    "retros covered": "one",
    "retro material": "one",
    "team core": "many",
    "domain skills": "one",
    "team scripts": "one",
    "team docs test": "one",
    "lessons record": "one",
    "OpenSpec configuration": "one",
    "notebooks": "one",
    "notebook test fixtures": "many",
    "kernel tests": "many",
    "watched at G2": "many",
    "code metrics record": "one",
    "metric areas": "many",
}


def map_text() -> str:
    return MAP.read_text(encoding="utf-8")


def test_the_repository_map_is_complete_and_true() -> None:
    assert structure_problems(map_text(), tracked_paths(ROOT), ROOT) == []


def test_a_new_untracked_file_is_listed_and_an_ignored_one_is_not(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    (tmp_path / ".gitignore").write_text("skip.txt\n", encoding="utf-8")
    (tmp_path / "probe_dir").mkdir()
    (tmp_path / "probe_dir" / "x.txt").write_text("x", encoding="utf-8")
    (tmp_path / "skip.txt").write_text("x", encoding="utf-8")
    assert sorted(tracked_paths(tmp_path)) == [".gitignore", "probe_dir/x.txt"]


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
        for p in (ROOT / "tests" / "team" / "unit").glob("test_run_notebooks*.py")
    }
    assert {p.rstrip("/") for p in map_keys(map_text())["kernel tests"]} == expected


# --- FT-2: the core cites the map ---------------------------------------------------


def core_texts() -> dict[str, str]:
    """Every core file of the map's ``team core`` key, by its path from the root."""
    keys = map_keys(map_text())
    return {
        p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
        for p in core_files(keys, ROOT)
    }


def test_the_core_key_holds_the_agents_the_skills_and_the_carried_records() -> None:
    # FT-3. Red: the map has no `team core` key yet.
    paths = set(map_keys(map_text()).get("team core", ()))
    assert {
        ".claude/agents/",
        ".claude/skills/",
        "docs/team/roster.md",
        "docs/team/prices.json",
        "docs/team/kpis.md",
        "docs/team/lessons.md",
        "docs/team/estimates.md",
    } <= paths


def test_no_core_path_is_the_profile_the_map_or_a_run_record() -> None:
    keys = map_keys(map_text())
    run_records = keys["run records"][0]
    for path in keys.get("team core", ()):
        assert path not in ("docs/team/profile.md", "STRUCTURE.md"), path
        assert not path.startswith(run_records), path


def test_the_core_files_are_found() -> None:
    names = core_texts()
    assert any(n.startswith(".claude/agents/") for n in names)
    assert any(n.startswith(".claude/skills/") for n in names)
    assert "docs/team/lessons.md" in names
    assert "docs/team/estimates.md" in names
    assert "docs/team/prices.json" in names


def test_every_core_file_cites_only_keys_of_the_map_and_never_the_profiles_paths() -> None:
    keys = set(map_keys(map_text()))
    problems = {
        name: found
        for name, text in core_texts().items()
        if (found := citation_problems(text, keys))
    }
    assert problems == {}


# --- FT-5: the core cites keys, not paths (D6 b) -------------------------------------------


def test_the_core_names_no_path_the_map_has_a_key_for() -> None:
    """Check the core's files for literal paths; files under tests/team/ are left out.

    ADR-39 rule 9 excludes tests/team/ from this check only: its samples are data.
    The term and map-citation checks still read those files.
    """
    keys = map_keys(map_text())
    assert path_checked(keys, ROOT), "the map's team core key carries no file"
    team_tests = ROOT / "tests" / "team"
    problems = [
        problem
        for path in path_checked(keys, ROOT)
        if team_tests not in path.parents
        for problem in core_path_problems(
            path.read_text(encoding="utf-8"), path.relative_to(ROOT).as_posix(), keys
        )
    ]
    assert problems == []


# --- FT-D: the core's scripts name no adapter location (ADR-39 rule 9) ----------------------


def core_scripts() -> list[Path]:
    return sorted(
        p for p in (ROOT / "scripts" / "team").rglob("*.py") if "__pycache__" not in p.parts
    )


def test_no_core_script_names_a_path_the_map_has_a_key_for() -> None:
    keys = map_keys(map_text())
    assert core_scripts(), "scripts/team/ holds no script"
    problems = [
        problem
        for path in core_scripts()
        for problem in code_path_problems(
            path.read_text(encoding="utf-8"), path.relative_to(ROOT).as_posix(), keys
        )
    ]
    assert problems == []


def test_no_core_script_finds_the_root_by_counting_parents_from_its_file() -> None:
    found = [
        path.relative_to(ROOT).as_posix()
        for path in core_scripts()
        if re.search(r"__file__[^;]{0,80}?parents\[", path.read_text(encoding="utf-8"), re.S)
    ]
    assert found == []


RECORD_FILES = {
    "ledger": "agent-runs.csv",
    "records": "work-records.csv",
    "agent-times": "agent-times.csv",
    "lead-calls": "lead-calls.csv",
    "defects": "defects.csv",
    "prices": "prices.json",
    "kpis": "kpis.md",
}


def test_each_record_file_the_core_names_is_an_entry_under_its_map_folder() -> None:
    # Boundary guard: the names `hidden_paths()` joins already match the map's entries.
    entries = entry_paths(map_text())
    joined = agent_args.hidden_paths()
    for option, name in RECORD_FILES.items():
        path = joined[option]
        assert path.name == name, option
        assert path.relative_to(ROOT).as_posix() in entries, f"{option}: {path}"


# --- FT-4: the run records apart (D6 c) ---------------------------------------------------

RUN_RECORD_KEYS = (
    "cost ledger",
    "work records",
    "time records",
    "suite times",
    "defects record",
    "retro log",
    "retros covered",
    "retro material",
    "code metrics record",
)


def test_every_run_record_lies_under_the_run_records_path() -> None:
    keys = map_keys(map_text())
    folder = keys["run records"][0]
    outside = [p for k in RUN_RECORD_KEYS for p in keys.get(k, ()) if not p.startswith(folder)]
    assert outside == []


def test_the_team_core_records_lie_in_the_team_folder() -> None:
    keys = map_keys(map_text())
    carried = records.map_path(records.CARRIED_RECORDS_KEY, ROOT / "STRUCTURE.md")
    # The profile has its own fixed place (ADR-38 rule 6), so it is left out.
    files = [
        Path(p)
        for p in keys.get("team core", ())
        if (ROOT / p).is_file() and Path(p).parent != Path() and p != "docs/team/profile.md"
    ]
    assert files, "the team core names no record file"
    assert {p.parent for p in files} == {carried}


def test_no_agent_or_skill_names_the_run_records_folder() -> None:
    run_records = map_keys(map_text())["run records"][0]
    literal = [
        name
        for name, text in core_texts().items()
        if name.startswith((".claude/agents/", ".claude/skills/"))
        and names_run_records(text, run_records)
    ]
    assert literal == []


# --- the domain skills, ADR-40 (FT-6 to FT-9) ----------------------------------------------


def test_the_domain_skills_key_is_one_folder_that_holds_a_readme_and_the_four_skills() -> None:
    paths = map_keys(map_text()).get("domain skills", ())
    assert paths == (".claude/domain-skills/",)
    folder = ROOT / paths[0]
    assert (folder / "README.md").is_file()
    assert {p.parent.name for p in folder.glob("*/SKILL.md")} == {
        "task-scheduling",
        "task-management-methods",
        "task-notifications",
        "task-tracker-market",
    }


def test_every_domain_skill_has_its_folder_as_name_a_description_and_no_other_field() -> None:
    assert domain_form_problems(map_keys(map_text()), ROOT) == []


def test_the_domain_skills_lie_apart_from_the_team_core() -> None:
    assert domain_apart_problems(map_keys(map_text())) == []


def test_an_agent_cites_the_domain_skills_key_when_the_folder_holds_a_skill() -> None:
    texts = [
        p.read_text(encoding="utf-8") for p in sorted((ROOT / ".claude" / "agents").glob("*.md"))
    ]
    assert domain_loader_problems(map_keys(map_text()), ROOT, texts) == []


def test_no_core_file_names_a_domain_skill() -> None:
    assert domain_name_problems(map_keys(map_text()), ROOT, core_texts()) == []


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
        "scripts/team/agent_costs.py",
        "scripts/team/team_lib/",
    } <= set(paths)
    assert [p for p in paths if not (ROOT / p).exists()] == []


def test_the_map_has_the_risk_register_and_the_estimates_record() -> None:
    keys = map_keys(map_text())
    assert keys.get("risk register") == ("docs/architecture/risks.md",)
    assert keys.get("estimates record") == ("docs/team/estimates.md",)


# --- the team core's scripts folder (ADR-39; design D3, D4) ----------------------------------


def test_the_map_has_the_team_scripts_folder_and_the_team_tests_folder() -> None:
    keys = map_keys(map_text())
    assert keys.get("team scripts") == ("scripts/team/",)
    assert {"scripts/team/", "tests/team/"} <= set(keys.get("team core", ()))
    assert {"scripts/team", "tests/team"} <= entry_paths(map_text())


def notebook_folder() -> str:
    """The folder the notebook's first code cell inserts into ``sys.path``."""
    notebook = json.loads((ROOT / "notebooks" / "team-analytics.ipynb").read_text("utf-8"))
    cell = next(c for c in notebook["cells"] if c["cell_type"] == "code")
    found = re.search(
        r'sys\.path\.insert\(0, str\(Path\.cwd\(\)\.parent / "([^"]+)"\)\)', "".join(cell["source"])
    )
    assert found, "the first cell inserts no folder"
    return found.group(1)


def folder_problems(
    mapped: str,
    pythonpath: list[str],
    mypy_path: str,
    ruff_src: list[str],
    core_root: str,
    notebook: str,
    guard_root: str,
) -> list[str]:
    """FT-C: every place that names the core's folder names the map's value."""
    problems = []
    if mapped not in pythonpath:
        problems.append("pytest pythonpath")
    if mypy_path != mapped:
        problems.append("mypy_path")
    if mapped not in ruff_src:
        problems.append("ruff src")
    for name, value in (("core_path", core_root), ("notebook", notebook), ("guard", guard_root)):
        if value != mapped:
            problems.append(name)
    return problems


def test_a_folder_that_differs_from_the_maps_value_is_found() -> None:
    good = ("scripts/team", ["tests", "scripts/team"], "scripts/team", ["src", "scripts/team"])
    assert folder_problems(*good, "scripts/team", "scripts/team", "scripts/team") == []
    assert folder_problems(*good, "scripts/core", "scripts", "scripts/team") == [
        "core_path",
        "notebook",
    ]
    assert folder_problems(
        "scripts/team", ["scripts"], "scripts", ["src"], "scripts/team", "scripts/team", "x"
    ) == ["pytest pythonpath", "mypy_path", "ruff src", "guard"]


def test_the_team_scripts_folder_is_the_same_everywhere_it_is_named() -> None:
    mapped = map_keys(map_text())["team scripts"][0].rstrip("/")
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))
    assert (
        folder_problems(
            mapped,
            project["tool"]["pytest"]["ini_options"]["pythonpath"],
            project["tool"]["mypy"]["mypy_path"],
            project["tool"]["ruff"]["src"],
            core_path.CORE_ROOT,
            notebook_folder(),
            guard_moves.CORE_ROOT,
        )
        == []
    )


# --- the run records live apart in records/team/ (D1, D2) ----------------------------------

RUN_RECORD_FILES = (
    "agent-runs.csv",
    "work-records.csv",
    "agent-times.csv",
    "lead-calls.csv",
    "defects.csv",
    "test-times.csv",
    "qa-times.csv",
    "retro-log.md",
)


def test_the_map_has_the_run_records_folder_with_its_three_keys() -> None:
    keys = map_keys(map_text())
    assert keys.get("run records") == ("records/team/",)
    assert keys.get("retros covered") == ("records/team/.retro",)
    assert keys.get("retro material") == ("records/team/retro/",)
    assert "records" in (p.split("/")[0] for p in entry_paths(map_text()))


def test_the_moved_files_keep_their_keys_under_the_run_records_folder() -> None:
    keys = map_keys(map_text())
    assert keys.get("cost ledger") == ("records/team/agent-runs.csv",)
    assert keys.get("work records") == ("records/team/work-records.csv",)
    assert keys.get("defects record") == ("records/team/defects.csv",)
    assert keys.get("retro log") == ("records/team/retro-log.md",)
    assert set(keys.get("time records", ())) == {
        "records/team/agent-times.csv",
        "records/team/lead-calls.csv",
    }
    assert set(keys.get("suite times", ())) == {
        "records/team/test-times.csv",
        "records/team/qa-times.csv",
    }
    assert "records/team/retro-log.md" in keys.get("draft files", ())


def test_no_run_record_is_left_in_the_team_folder() -> None:
    folder = ROOT / "docs" / "team"
    left = [n for n in (*RUN_RECORD_FILES, ".retro", "retro") if (folder / n).exists()]
    assert left == []
    assert [n for n in RUN_RECORD_FILES if not (ROOT / "records" / "team" / n).is_file()] == []
    assert (ROOT / "records" / "team" / ".retro").is_file()
    assert (ROOT / "records" / "team" / "retro").is_dir()
