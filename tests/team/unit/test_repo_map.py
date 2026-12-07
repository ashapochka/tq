"""Tests of the repository map's key reader (ADR-37, D3)."""

import re
from pathlib import Path

import pytest

from team_lib import repo_map
from team_lib.repo_map import key_table, map_keys

KEY_MAP = """# Structure

## Keys

| Key | Count | What it is |
|---|---|---|
| source | one | the code |
| tests | one | the tests |
| scripts | many | the scripts |

## Product

- `src/` (key: source): the code
"""
KEYS = {"source": "one", "tests": "one", "scripts": "many"}


def test_the_key_table_gives_each_key_its_count() -> None:
    assert key_table(KEY_MAP) == KEYS


def test_a_text_without_a_keys_section_has_an_empty_table() -> None:
    assert key_table("# Structure\n\n## Product\n- `src/`: code\n") == {}


def test_a_table_outside_the_keys_section_is_not_the_key_table() -> None:
    text = KEY_MAP + "\n## Kinds\n\n| Record | Source |\n|---|---|\n| specs | `x` |\n"
    assert key_table(text) == KEYS


def test_the_map_is_structure_md() -> None:
    assert Path("STRUCTURE.md") == repo_map.MAP_PATH


def test_an_empty_text_gives_an_empty_dict() -> None:
    assert map_keys("") == {}


def test_a_key_tag_gives_the_entry_path() -> None:
    text = "- `docs/risks.md` (key: risk register): the register.\n"
    assert map_keys(text) == {"risk register": ("docs/risks.md",)}


def test_keys_tag_gives_each_key_the_path() -> None:
    text = "- `scripts/run.py` (keys: check scripts, watched at G2): the gates.\n"
    assert map_keys(text) == {
        "check scripts": ("scripts/run.py",),
        "watched at G2": ("scripts/run.py",),
    }


def test_indented_sub_entries_are_read() -> None:
    text = "- `scripts/` : the scripts.\n  - `scripts/a.py` (key: k): a.\n"
    assert map_keys(text) == {"k": ("scripts/a.py",)}


def test_entries_without_tag_or_description_are_skipped_or_read() -> None:
    text = "- `a/`: no tag.\n  - `a/b.py` (key: k)\n  - `a/c.py`\nProse line.\n"
    assert map_keys(text) == {"k": ("a/b.py",)}


def test_a_key_on_several_entries_keeps_the_map_order() -> None:
    text = "- `z.py` (key: w): z.\n- `a.py` (keys: other, w): a.\n  - `m.py` (key: w): m.\n"
    assert map_keys(text)["w"] == ("z.py", "a.py", "m.py")


@pytest.mark.parametrize("tag", ["(keys watched at G2)", "(keys: a, b"])
def test_a_malformed_tag_raises_with_the_line_number(tag: str) -> None:
    line = f"- `x.py` {tag}: text"
    message = re.escape(f"line 3: a key tag that does not parse: {line}")
    with pytest.raises(ValueError, match=f"^{message}$"):
        map_keys(f"intro\n- `ok.py` (key: k): fine\n{line}\n")


def test_read_keys_gives_the_keys_of_a_readable_map(tmp_path: Path) -> None:
    path = tmp_path / "STRUCTURE.md"
    path.write_text("- `a/` (key: k): a.\n", encoding="utf-8")
    assert repo_map.read_keys(path) == {"k": ("a/",)}


def test_read_keys_of_a_missing_file_raise_with_the_reason(tmp_path: Path) -> None:
    path = tmp_path / "STRUCTURE.md"
    message = re.escape(f"cannot read {path}: No such file or directory")
    with pytest.raises(ValueError, match=f"^{message}$"):
        repo_map.read_keys(path)


def test_read_keys_of_a_malformed_tag_raise_with_the_line(tmp_path: Path) -> None:
    path = tmp_path / "STRUCTURE.md"
    line = "- `x.py` (keys: a, b: text"
    path.write_text(f"ok\n{line}\n", encoding="utf-8")
    message = re.escape(f"{path}: line 2: a key tag that does not parse: {line}")
    with pytest.raises(ValueError, match=f"^{message}$"):
        repo_map.read_keys(path)


def test_the_root_is_the_start_itself_when_it_holds_the_map(tmp_path: Path) -> None:
    (tmp_path / "STRUCTURE.md").write_text("", encoding="utf-8")
    assert repo_map.repository_root(tmp_path) == tmp_path


def test_the_root_is_the_nearest_ancestor_that_holds_the_map(tmp_path: Path) -> None:
    (tmp_path / "STRUCTURE.md").write_text("", encoding="utf-8")
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "STRUCTURE.md").write_text("", encoding="utf-8")
    deep = tmp_path / "a" / "b" / "c"
    deep.mkdir(parents=True)
    assert repo_map.repository_root(deep) == tmp_path / "a"
    assert repo_map.repository_root(tmp_path / "a" / "b") == tmp_path / "a"


def test_a_folder_named_like_the_map_is_not_the_map(tmp_path: Path) -> None:
    (tmp_path / "STRUCTURE.md").write_text("", encoding="utf-8")
    (tmp_path / "x" / "STRUCTURE.md").mkdir(parents=True)
    assert repo_map.repository_root(tmp_path / "x") == tmp_path


def test_without_a_map_in_reach_the_root_raises_with_its_text(tmp_path: Path) -> None:
    start = tmp_path / "x" / "y"
    start.mkdir(parents=True)
    # The folders above tmp_path may hold a map; the message is the check, so stop the climb
    # by running only when none does.
    if any((folder / "STRUCTURE.md").is_file() for folder in tmp_path.parents):
        pytest.skip("a STRUCTURE.md lies above the temporary folder")
    message = re.escape(f"no STRUCTURE.md in {start} or any folder above it")
    with pytest.raises(ValueError, match=f"^{message}$"):
        repo_map.repository_root(start)


def test_watched_paths_are_the_paths_under_the_watched_key(tmp_path: Path) -> None:
    from team_lib.repo_map import watched_paths

    path = tmp_path / "STRUCTURE.md"
    path.write_text(
        "- `a.py` (key: other): a.\n"
        "- `b.py` (keys: x, watched at G2): b.\n"
        "- `c/` (key: watched at G2): c.\n",
        encoding="utf-8",
    )
    assert watched_paths(path) == ("b.py", "c/")


def test_watched_paths_of_a_missing_file_raise_with_the_reason(tmp_path: Path) -> None:
    from team_lib.repo_map import watched_paths

    path = tmp_path / "STRUCTURE.md"
    message = re.escape(f"cannot read {path}: No such file or directory")
    with pytest.raises(ValueError, match=f"^{message}$"):
        watched_paths(path)


def test_watched_paths_without_the_key_raise(tmp_path: Path) -> None:
    from team_lib.repo_map import watched_paths

    path = tmp_path / "STRUCTURE.md"
    path.write_text("- `a.py` (key: other): a.\n", encoding="utf-8")
    message = re.escape(f'{path} lists no path under the key "watched at G2"')
    with pytest.raises(ValueError, match=f"^{message}$"):
        watched_paths(path)


def test_watched_paths_of_a_malformed_tag_raise_with_the_line(tmp_path: Path) -> None:
    from team_lib.repo_map import watched_paths

    path = tmp_path / "STRUCTURE.md"
    line = "- `x.py` (keys: a, b: text"
    path.write_text(f"- `ok.py` (key: k): fine\n{line}\n", encoding="utf-8")
    message = re.escape(f"{path}: line 2: a key tag that does not parse: {line}")
    with pytest.raises(ValueError, match=f"^{message}$"):
        watched_paths(path)
