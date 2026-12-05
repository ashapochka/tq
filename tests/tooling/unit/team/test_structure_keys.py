"""Samples for the map's key checks (FT-1) and the core citation check (FT-2), ADR-37.

The checks are in ``tests/support/map_key_checks.py`` and call the reader
``scripts/team_lib/repo_map.py``, which makes these tests tooling tests (ADR-36 decision 6).
``tests/shared/unit/test_structure_map_shared.py`` runs the checks on the repository.
"""

from pathlib import Path

from support.map_key_checks import citation_problems, entry_paths, key_problems, key_table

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
