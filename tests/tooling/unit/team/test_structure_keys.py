"""Samples for the map's key checks (FT-1) and the core citation check (FT-2), ADR-37.

The checks are in ``tests/support/map_key_checks.py`` and call the reader
``scripts/team/team_lib/repo_map.py``, which makes these tests tooling tests (ADR-36 decision 6).
``tests/shared/unit/test_structure_map_shared.py`` runs the checks on the repository.
"""

from pathlib import Path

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
from support.profile_checks import project_terms

SAMPLE_MAP = """# Structure

## Keys

| Key | Count | What it is |
|---|---|---|
| source | one | the code |
| tests | one | the tests |
| scripts | many | the scripts |

## Product

- `src/` (key: source): the code
- `tests/` (key: tests): the tests
- `scripts/a.py` (key: scripts): a script
- `scripts/`: the folder
  - `scripts/sub/` (key: scripts)
"""


def sample_root(tmp_path: Path) -> Path:
    for folder in ("src", "tests", "scripts/sub"):
        (tmp_path / folder).mkdir(parents=True)
    (tmp_path / "scripts" / "a.py").write_text("x", encoding="utf-8")
    return tmp_path


def problems_of(text: str, tmp_path: Path) -> list[str]:
    return key_problems(text, sample_root(tmp_path))


# --- the key table ------------------------------------------------------------


def test_the_key_table_gives_each_key_its_count() -> None:
    assert key_table(SAMPLE_MAP) == {"source": "one", "tests": "one", "scripts": "many"}


def test_a_text_without_a_keys_section_has_an_empty_table() -> None:
    assert key_table("# Structure\n\n## Product\n- `src/`: code\n") == {}


def test_a_table_outside_the_keys_section_is_not_the_key_table() -> None:
    text = SAMPLE_MAP + "\n## Kinds\n\n| Record | Source |\n|---|---|\n| specs | `x` |\n"
    assert key_table(text) == {"source": "one", "tests": "one", "scripts": "many"}


# --- FT-1 ---------------------------------------------------------------------


def test_a_sound_map_has_no_key_problems(tmp_path: Path) -> None:
    # Boundary guard: a sound map must give no problem, so no check above is too eager.
    assert problems_of(SAMPLE_MAP, tmp_path) == []


def test_a_tag_that_names_no_table_key_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("(key: tests)", "(key: ghost)")
    problems = problems_of(text, tmp_path)
    assert "key 'ghost' is not in the key table" in problems


def test_a_table_key_that_no_entry_carries_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace(" (key: tests)", "")
    assert "key 'tests' is carried by no entry" in problems_of(text, tmp_path)


def test_a_one_key_on_two_entries_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("(key: tests)", "(key: source)")
    problems = problems_of(text, tmp_path)
    assert "key 'source': a one key has exactly one entry, found 2" in problems


def test_a_many_key_may_have_several_entries(tmp_path: Path) -> None:
    # Boundary guard: `scripts` is a many key on two entries and gives no problem.
    assert [p for p in problems_of(SAMPLE_MAP, tmp_path) if "scripts" in p] == []


def test_a_count_that_is_not_one_or_many_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("| source | one |", "| source | few |")
    assert "key 'source': count must be one or many, not 'few'" in problems_of(text, tmp_path)


def test_a_path_with_two_entry_lines_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP + "- `src`: the code again\n"
    assert "path has two entry lines: src" in problems_of(text, tmp_path)


def test_an_indented_entry_counts_as_a_second_entry_line(tmp_path: Path) -> None:
    text = SAMPLE_MAP + "  - `scripts/a.py`: again\n"
    assert "path has two entry lines: scripts/a.py" in problems_of(text, tmp_path)


def test_a_tag_that_does_not_parse_is_a_problem_not_a_raise(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("(key: tests)", "(key: tests")
    problems = problems_of(text, tmp_path)
    assert len(problems) == 1
    assert "a key tag that does not parse" in problems[0]
    assert "(key: tests" in problems[0]


def test_a_value_that_does_not_exist_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP + "- `ghost/` (key: scripts): gone\n"
    assert "key 'scripts': path does not exist: ghost/" in problems_of(text, tmp_path)


# --- the entries ---------------------------------------------------------------


def test_entry_paths_include_indented_entries_and_drop_the_slash() -> None:
    assert entry_paths(SAMPLE_MAP) == {"src", "tests", "scripts/a.py", "scripts", "scripts/sub"}
    assert entry_paths("no entries here\n") == set()


# --- FT-2 ---------------------------------------------------------------------

KEYS = {"source", "tests"}


def test_a_core_file_citing_known_keys_has_no_problems() -> None:
    text = "Read (map: source) and (map: source, tests); see (profile: Scripts), (profile: Gates)."
    assert citation_problems(text, KEYS) == []


def test_a_cited_key_that_is_not_in_the_table_is_found() -> None:
    problems = citation_problems("Look at (map: ghost).", KEYS)
    assert problems == ["cites the map key 'ghost', which is not in the key table"]


def test_only_the_unknown_key_of_a_list_is_found() -> None:
    problems = citation_problems("Look at (map: source, ghost, tests).", KEYS)
    assert problems == ["cites the map key 'ghost', which is not in the key table"]


def test_the_old_paths_wording_is_found() -> None:
    assert len(citation_problems("As in (profile: Paths).", KEYS)) == 1
    assert len(citation_problems("As the profile's Paths say.", KEYS)) == 1
    both = citation_problems("(profile: Paths) and the profile's Paths", KEYS)
    assert len(both) == 2


def test_an_adapter_line_pointing_at_the_removed_paths_section_is_found() -> None:
    # Mutation: drop the `docs/team/profile\.md` (Paths` alternative of PROFILE_PATHS_WORDING.
    assert len(citation_problems("- `docs/team/profile.md` (Paths, Gates)", KEYS)) == 1


def test_a_citation_after_a_semicolon_or_comma_is_checked() -> None:
    # Mutation: restore MAP_CITATION to `\(map: ([^)]*)\)`.
    for text in ("(profile: Gates; map: ghost)", "(see the rules, map: ghost)"):
        expected = ["cites the map key 'ghost', which is not in the key table"]
        assert citation_problems(text, KEYS) == expected
    assert citation_problems("(profile: Gates; map: source)", KEYS) == []


def test_every_map_group_of_one_parenthesis_is_checked() -> None:
    # Mutation: read only the last group in MAP_GROUP's use (findall(inside)[-1:]).
    problems = citation_problems("(map: no such key; never x, map: tests)", KEYS)
    assert problems == ["cites the map key 'no such key', which is not in the key table"]


# --- the core files and D6 b (ADR-38 rule 6) -------------------------------------------

PATH_KEYS = {
    "scripts": ("scripts/",),
    "changes in progress": ("openspec/changes/",),
    "retros covered": ("records/team/.retro",),
    "team core": (".claude/agents/", "docs/team/roster.md"),
}


def names(token: str, key: str) -> str:
    return f'core: names {token}, the map\'s "{key}"; cite the key'


def test_a_token_equal_to_a_keys_path_is_found() -> None:
    text = "Read `records/team/.retro` first."
    assert core_path_problems(text, "core", PATH_KEYS) == [
        names("records/team/.retro", "retros covered")
    ]


def test_a_token_under_a_folder_keys_path_is_found() -> None:
    text = "See `openspec/changes/x/tasks.md` and `scripts/a.py`."
    assert core_path_problems(text, "core", PATH_KEYS) == [
        names("openspec/changes/x/tasks.md", "changes in progress"),
        names("scripts/a.py", "scripts"),
    ]


def test_a_token_under_a_team_core_path_passes() -> None:
    text = "See `.claude/agents/a.md` and `docs/team/roster.md`."
    assert core_path_problems(text, "core", PATH_KEYS) == []


def test_the_map_and_the_profile_may_be_named() -> None:
    keys = PATH_KEYS | {"map": ("STRUCTURE.md",), "profile": ("docs/team/profile.md",)}
    assert core_path_problems("`STRUCTURE.md` and `docs/team/profile.md`", "core", keys) == []


def test_a_token_that_goes_past_a_file_keys_path_is_not_that_key() -> None:
    assert core_path_problems("`records/team/.retrox`", "core", PATH_KEYS) == []


def test_a_token_matching_two_keys_gives_one_message_naming_the_first() -> None:
    keys = {"retro material": ("records/team/",), "retros covered": ("records/team/.retro",)}
    assert core_path_problems("`records/team/.retro`", "core", keys) == [
        names("records/team/.retro", "retro material")
    ]


def test_a_token_without_a_slash_or_not_in_the_map_is_ignored() -> None:
    text = "`scripts` and `.retro` and `docs/elsewhere/x.md` and plain scripts/a.py"
    assert core_path_problems(text, "core", PATH_KEYS) == []


def test_a_sample_agent_text_with_a_literal_retro_path_fails() -> None:
    agent = "---\nname: x\n---\nThe retro reads `records/team/.retro`."
    assert core_path_problems(agent, "agent x", PATH_KEYS) != []


def test_a_text_naming_the_run_records_folder_is_found() -> None:
    assert names_run_records("It reads records/team/x.csv.", "records/team/")
    assert not names_run_records("It reads the run records folder.", "records/team/")


def make_core(tmp_path: Path) -> dict[str, tuple[str, ...]]:
    for name in (
        ".claude/agents/a.md",
        ".claude/agents/sub/b.json",
        ".claude/agents/c.txt",
        "docs/team/roster.md",
        "docs/team/lessons.md",
        "docs/team/estimates.md",
    ):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x", encoding="utf-8")
    return {
        "team core": (
            ".claude/agents/",
            "docs/team/roster.md",
            "docs/team/lessons.md",
            "docs/team/estimates.md",
        ),
        "lessons record": ("docs/team/lessons.md",),
        "estimates record": ("docs/team/estimates.md",),
    }


def test_core_files_are_the_entries_files_and_the_folders_md_and_json_sorted(
    tmp_path: Path,
) -> None:
    keys = make_core(tmp_path)
    assert core_files(keys, tmp_path) == [
        tmp_path / ".claude/agents/a.md",
        tmp_path / ".claude/agents/sub/b.json",
        tmp_path / "docs/team/estimates.md",
        tmp_path / "docs/team/lessons.md",
        tmp_path / "docs/team/roster.md",
    ]


def test_core_files_take_py_files_at_any_depth_and_skip_pycache(tmp_path: Path) -> None:
    for name in ("scripts/team/a.py", "scripts/team/sub/b.py", "scripts/team/__pycache__/c.py"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x", encoding="utf-8")
    (tmp_path / "scripts/team/notes.txt").write_text("x", encoding="utf-8")
    keys = {"team core": ("scripts/team/",)}
    assert core_files(keys, tmp_path) == [
        tmp_path / "scripts/team/a.py",
        tmp_path / "scripts/team/sub/b.py",
    ]


# --- code_path_problems (ADR-39 rule 9 ii) ---------------------------------------------

CODE_KEYS = {
    "defect log": ("qa/DEFECTS.md",),
    "work plan": ("PLAN.md",),
    "QA folder": ("qa/",),
    "run records": ("records/team/",),
    "map": ("STRUCTURE.md",),
    "profile": ("docs/team/profile.md",),
    "team core": ("scripts/team/", "docs/team/prices.json"),
}


def test_a_string_constant_equal_to_a_keys_path_is_found() -> None:
    source = 'PLAN = "PLAN.md"\n'
    assert code_path_problems(source, "core.py", CODE_KEYS) == [
        'core.py: names PLAN.md, the map\'s "work plan"; cite the key'
    ]


def test_a_string_constant_under_a_folder_keys_path_is_found() -> None:
    source = 'x = "records/team/agent-runs.csv"\n'
    assert code_path_problems(source, "core.py", CODE_KEYS) == [
        'core.py: names records/team/agent-runs.csv, the map\'s "run records"; cite the key'
    ]


def test_a_slash_chain_of_constants_is_found() -> None:
    source = 'from pathlib import Path\n\nx = Path(base) / "qa" / "DEFECTS.md"\n'
    assert code_path_problems(source, "core.py", CODE_KEYS) == [
        'core.py: names qa/DEFECTS.md, the map\'s "defect log"; cite the key'
    ]


def test_a_chain_naming_a_folder_without_its_slash_is_found() -> None:
    source = 'x = base / "records" / "team"\n'
    assert code_path_problems(source, "core.py", CODE_KEYS) == [
        'core.py: names records/team, the map\'s "run records"; cite the key'
    ]


def test_a_lone_constant_operand_of_a_slash_is_compared_as_the_folder_key_path() -> None:
    keys = {**CODE_KEYS, "notebooks": ("notebooks/",)}
    assert code_path_problems('x = base / "notebooks"\n', "core.py", keys) == [
        'core.py: names notebooks, the map\'s "notebooks"; cite the key'
    ]


def test_a_constant_folder_followed_by_a_computed_name_is_compared() -> None:
    keys = {**CODE_KEYS, "notebooks": ("notebooks/",)}
    assert code_path_problems('x = base / "notebooks" / name\n', "core.py", keys) == [
        'core.py: names notebooks, the map\'s "notebooks"; cite the key'
    ]


def test_a_constant_chain_followed_by_a_computed_name_is_compared() -> None:
    source = 'x = base / "records" / "team" / name\n'
    assert code_path_problems(source, "core.py", CODE_KEYS) == [
        'core.py: names records/team, the map\'s "run records"; cite the key'
    ]


def test_a_bare_constant_outside_a_slash_is_not_a_folder_name() -> None:
    # Boundary guard: a word that is no path stays free.
    keys = {**CODE_KEYS, "notebooks": ("notebooks/",)}
    assert code_path_problems('x = "notebooks"\n', "core.py", keys) == []


def test_the_map_the_profile_and_the_core_paths_are_exempt() -> None:
    source = (
        'a = "STRUCTURE.md"\nb = "docs/team/profile.md"\nc = "scripts/team/x.py"\n'
        'd = root / "docs" / "team" / "prices.json"\ne = "docs/team/prices.json"\n'
    )
    assert code_path_problems(source, "core.py", CODE_KEYS) == []


def test_a_constant_that_is_no_key_path_gives_no_problem() -> None:
    # Boundary guard: a sound script gives nothing, so the scan is not too eager.
    source = 'x = "qa"\ny = base / "work" / "other.csv"\nz = "records/elsewhere/x.csv"\n'
    assert code_path_problems(source, "core.py", CODE_KEYS) == []


def test_project_terms_leave_out_a_script_under_a_team_core_entry() -> None:
    profile = (
        "## Product\n\n- name: `tq`\n\n## Scripts\n\n"
        "- gate command: `uv run python scripts/run_gates.py`\n"
        "- costs: `uv run python scripts/team/agent_costs.py`\n"
    )
    keys = {"team core": ("scripts/team/",)}
    assert project_terms(profile, keys) == {"tq", "run_gates.py"}
    assert project_terms(profile) == {"tq", "run_gates.py", "agent_costs.py"}


def test_path_checked_leaves_out_the_records_with_entries(tmp_path: Path) -> None:
    keys = make_core(tmp_path)
    assert path_checked(keys, tmp_path) == [
        tmp_path / ".claude/agents/a.md",
        tmp_path / ".claude/agents/sub/b.json",
        tmp_path / "docs/team/roster.md",
    ]


# --- the domain skills, ADR-40 (FT-6 to FT-9) -----------------------------------------------

DOMAIN_KEYS = {"domain skills": (".claude/domain-skills/",), "team core": (".claude/skills/",)}
GOOD_SKILL = "---\nname: alpha\ndescription: A skill.\n---\nBody\n"
NO_KEY = "the map has no 'domain skills' key"


def make_domain(tmp_path: Path, text: str = GOOD_SKILL, folder: str = "alpha") -> Path:
    skill = tmp_path / ".claude" / "domain-skills" / folder / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text(text, encoding="utf-8")
    return tmp_path


def test_a_sound_domain_skill_has_no_form_problem(tmp_path: Path) -> None:
    # Boundary guard: a sound skill gives no problem, so the checks below are not too eager.
    assert domain_form_problems(DOMAIN_KEYS, make_domain(tmp_path)) == []


def test_a_domain_skill_whose_name_differs_from_its_folder_is_found(tmp_path: Path) -> None:
    root = make_domain(tmp_path, GOOD_SKILL.replace("name: alpha", "name: beta"))
    assert domain_form_problems(DOMAIN_KEYS, root) == ["alpha: name must equal the folder"]


def test_a_domain_skill_without_a_description_is_found(tmp_path: Path) -> None:
    root = make_domain(tmp_path, "---\nname: alpha\n---\nBody\n")
    assert domain_form_problems(DOMAIN_KEYS, root) == ["alpha: no description"]


def test_a_domain_skill_with_another_field_is_found(tmp_path: Path) -> None:
    root = make_domain(tmp_path, GOOD_SKILL.replace("---\nBody", "tools: Read\n---\nBody"))
    assert domain_form_problems(DOMAIN_KEYS, root) == ["alpha: field 'tools' is not allowed"]


def test_a_domain_skill_with_a_hyphenated_field_is_found(tmp_path: Path) -> None:
    root = make_domain(tmp_path, GOOD_SKILL.replace("---\nBody", "allowed-tools: Bash\n---\nBody"))
    assert domain_form_problems(DOMAIN_KEYS, root) == [
        "alpha: field 'allowed-tools' is not allowed"
    ]


def test_a_domain_path_sharing_only_a_prefix_with_a_core_path_is_no_overlap() -> None:
    keys = {"domain skills": (".claude/skills-domain/",), "team core": (".claude/skills",)}
    assert domain_apart_problems(keys) == []


def test_a_map_without_the_domain_skills_key_fails_every_domain_check(tmp_path: Path) -> None:
    assert domain_form_problems({}, tmp_path) == [NO_KEY]
    assert domain_apart_problems({}) == [NO_KEY]
    assert domain_loader_problems({}, tmp_path, []) == [NO_KEY]
    assert domain_name_problems({}, tmp_path, {}) == [NO_KEY]


def test_domain_skills_apart_from_the_team_core_have_no_problem() -> None:
    assert domain_apart_problems(DOMAIN_KEYS) == []


def test_a_domain_path_under_a_core_path_is_found() -> None:
    keys = {"domain skills": (".claude/skills/domain/",), "team core": (".claude/skills/",)}
    assert len(domain_apart_problems(keys)) == 1


def test_a_core_path_under_the_domain_path_is_found() -> None:
    keys = {
        "domain skills": (".claude/domain-skills/",),
        "team core": (".claude/domain-skills/x/",),
    }
    assert len(domain_apart_problems(keys)) == 1


def test_a_folder_that_holds_a_domain_skill_needs_an_agent_that_cites_the_key(
    tmp_path: Path,
) -> None:
    root = make_domain(tmp_path)
    assert domain_loader_problems(DOMAIN_KEYS, root, ["Read it (map: domain skills)."]) == []
    assert domain_loader_problems(DOMAIN_KEYS, root, ["Read (map: specs, domain skills)"]) == []
    assert len(domain_loader_problems(DOMAIN_KEYS, root, ["no citation", "(map: specs)"])) == 1


def test_an_empty_domain_folder_needs_no_loader(tmp_path: Path) -> None:
    (tmp_path / ".claude" / "domain-skills").mkdir(parents=True)
    assert domain_loader_problems(DOMAIN_KEYS, tmp_path, []) == []


def test_a_core_file_that_names_a_domain_skill_is_found(tmp_path: Path) -> None:
    root = make_domain(tmp_path)
    texts = {"a.md": "Use `alpha` now.", "b.md": "Plain alpha, `other`."}
    assert domain_name_problems(DOMAIN_KEYS, root, texts) == [
        "a.md: names the domain skill `alpha`"
    ]
