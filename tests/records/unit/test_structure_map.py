"""Checks that ``STRUCTURE.md`` maps every tracked or new entry and names no missing path.

The map describes each top-level entry of the repository (tracked files and new files
that are not ignored) and, inside the container folders, each second-level entry. A path
counts as described when a line starts with ``- `<path>```; a trailing slash is ignored.
Every backticked value anywhere in the map that looks like a path must exist.
The checker is in ``tests/support/structure_checks.py``. This file tests it on samples that
break it; ``tests/shared/unit/test_structure_map_shared.py`` runs it on the repository
and lists the files of a git repository.
"""

from pathlib import Path

import pytest

from support.samples import broken
from support.structure_checks import structure_problems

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


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        pytest.param(
            broken(SAMPLE_MAP, "- `README.md`: the user docs\n", ""),
            "not described: README.md",
            id="an undescribed top-level entry",
        ),
        pytest.param(
            broken(SAMPLE_MAP, "- `docs/team/`: the team\n", ""),
            "not described: docs/team",
            id="an undescribed second-level entry of the docs folder",
        ),
        pytest.param(
            broken(SAMPLE_MAP, "- `records/team/`: the run records\n", ""),
            "not described: records/team",
            id="an undescribed second-level entry of the records folder",
        ),
        pytest.param(
            SAMPLE_MAP + "\n| Kind | File |\n|---|---|\n| notes | `docs/ghost.csv` |\n",
            "path does not exist: docs/ghost.csv",
            id="a ghost path in a table cell",
        ),
        pytest.param(
            broken(SAMPLE_MAP, "the user docs", "see `docs/gone.md` and `docs/notes.md`"),
            "path does not exist: docs/gone.md",
            id="a ghost path inside a bullet text",
        ),
        pytest.param(
            broken(SAMPLE_MAP, "the user docs", "see `GHOST.md` first"),
            "path does not exist: GHOST.md",
            id="a missing top-level file with a dot but no slash",
        ),
    ],
)
def test_a_map_with_one_gap_or_ghost_is_found(tmp_path: Path, text: str, problem: str) -> None:
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == [problem]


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


def test_a_value_with_a_wildcard_placeholder_or_space_is_not_a_path(tmp_path: Path) -> None:
    text = SAMPLE_MAP + "Use `<dir>/x.md`, `*.py`, `~/a.txt`, `two words.md` and `tq`.\n"
    assert structure_problems(text, SAMPLE_TRACKED, sample_root(tmp_path)) == []
