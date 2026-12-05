"""Checks that ``STRUCTURE.md`` maps every tracked or new entry and names no missing path.

The map describes each top-level entry of the repository (tracked files and new files
that are not ignored) and, inside the container folders, each second-level entry. A path
counts as described when a line starts with ``- `<path>```; a trailing slash is ignored.
Every backticked value anywhere in the map that looks like a path must exist.
The checker is in ``tests/support/structure_checks.py``. This file tests it on samples that
break it; ``tests/shared/unit/test_structure_map_shared.py`` runs it on the repository.
"""

from pathlib import Path

from support.git_repo import git
from support.structure_checks import structure_problems, tracked_paths

# --- the checker can fail ------------------------------------------------------

SAMPLE_TRACKED = [
    "README.md",
    "docs/team/profile.md",
    "docs/notes.md",
    "records/team/retro-log.md",
    "src/tq/cli.py",
]
SAMPLE_MAP = """# Structure
## Product
- `README.md`: the user docs
- `docs/`: documents
- `docs/team/`: the team
- `docs/notes.md`: notes
- `records/`: the records
- `records/team/`: the run records
- `src/`: source
- `src/tq/`: the package
"""


def sample_root(tmp_path: Path) -> Path:
    for path in SAMPLE_TRACKED:
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x", encoding="utf-8")
    return tmp_path


def test_a_complete_map_has_no_problems(tmp_path: Path) -> None:
    assert structure_problems(SAMPLE_MAP, SAMPLE_TRACKED, sample_root(tmp_path)) == []


def test_an_undescribed_top_level_entry_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("- `README.md`: the user docs\n", "")
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == [
        "not described: README.md"
    ]


def test_an_undescribed_second_level_entry_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("- `docs/team/`: the team\n", "")
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == [
        "not described: docs/team"
    ]


def test_an_undescribed_entry_of_the_records_folder_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("- `records/team/`: the run records\n", "")
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == [
        "not described: records/team"
    ]


def test_a_third_level_entry_is_not_required(tmp_path: Path) -> None:
    tracked = [*SAMPLE_TRACKED, "src/tq/deep/more.py"]
    root = sample_root(tmp_path)
    assert structure_problems(SAMPLE_MAP, tracked, root) == []


def test_a_second_level_entry_is_not_required_outside_a_container(tmp_path: Path) -> None:
    tracked = [*SAMPLE_TRACKED, "other/inner.txt"]
    root = sample_root(tmp_path)
    (root / "other").mkdir()
    text = SAMPLE_MAP + "- `other/`: other\n"
    assert structure_problems(text, tracked, root) == []


def test_a_described_path_that_does_not_exist_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP + "- `ghost/`: gone\n- `docs/missing.md`: gone\n"
    root = sample_root(tmp_path)
    assert structure_problems(text, SAMPLE_TRACKED, root) == [
        "path does not exist: docs/missing.md",
        "path does not exist: ghost",
    ]


def test_a_trailing_slash_does_not_matter(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("`docs/team/`", "`docs/team`").replace("`src/`", "`src`")
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == []


def test_only_bullets_that_start_with_a_path_describe_it(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("- `README.md`: the user docs", "See `README.md` here")
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == [
        "not described: README.md"
    ]


def test_a_ghost_path_in_a_table_cell_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP + "\n| Kind | File |\n|---|---|\n| notes | `docs/ghost.csv` |\n"
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == [
        "path does not exist: docs/ghost.csv"
    ]


def test_a_ghost_path_inside_a_bullet_text_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("the user docs", "see `docs/gone.md` and `docs/notes.md`")
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == [
        "path does not exist: docs/gone.md"
    ]


def test_a_missing_top_level_file_with_a_dot_but_no_slash_is_found(tmp_path: Path) -> None:
    text = SAMPLE_MAP.replace("the user docs", "see `GHOST.md` first")
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == [
        "path does not exist: GHOST.md"
    ]


def test_a_value_with_a_wildcard_placeholder_or_space_is_not_a_path(tmp_path: Path) -> None:
    text = SAMPLE_MAP + "Use `<dir>/x.md`, `*.py`, `~/a.txt`, `two words.md` and `tq`.\n"
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == []


# --- the file listing ----------------------------------------------------------


def test_a_new_untracked_file_is_listed_and_an_ignored_one_is_not(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    (tmp_path / ".gitignore").write_text("skip.txt\n", encoding="utf-8")
    (tmp_path / "probe_dir").mkdir()
    (tmp_path / "probe_dir" / "x.txt").write_text("x", encoding="utf-8")
    (tmp_path / "skip.txt").write_text("x", encoding="utf-8")
    assert sorted(tracked_paths(tmp_path)) == [".gitignore", "probe_dir/x.txt"]
