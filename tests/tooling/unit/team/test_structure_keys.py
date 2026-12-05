"""Samples for the map's key checks (FT-1) and the core citation check (FT-2), ADR-37.

The checks are in ``tests/support/map_key_checks.py`` and call the reader
``scripts/team_lib/repo_map.py``, which makes these tests tooling tests (ADR-36 decision 6).
``tests/shared/unit/test_structure_map_shared.py`` runs the checks on the repository.
"""

from pathlib import Path

from support.map_key_checks import (
    citation_problems,
    core_files,
    core_path_problems,
    entry_paths,
    key_problems,
    key_table,
    names_run_records,
    path_checked,
)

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


def test_path_checked_leaves_out_the_records_with_entries(tmp_path: Path) -> None:
    keys = make_core(tmp_path)
    assert path_checked(keys, tmp_path) == [
        tmp_path / ".claude/agents/a.md",
        tmp_path / ".claude/agents/sub/b.json",
        tmp_path / "docs/team/roster.md",
    ]
