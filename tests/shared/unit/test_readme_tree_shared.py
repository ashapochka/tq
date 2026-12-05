"""The README package tree against the files under ``src/tq`` (reads the README and the code).

The reader is in ``tests/support/readme_tree.py``; its samples are in
``tests/records/unit/test_readme_tree.py``.
"""

from pathlib import Path

from support.readme_tree import source_paths, tree_paths

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src" / "tq"
README = ROOT / "README.md"


def test_readme_tree_lists_every_source_file_and_nothing_else() -> None:
    listed = tree_paths(README.read_text(encoding="utf-8"))
    actual = source_paths(SRC)
    assert sorted(actual - listed) == [], "files missing from the README tree"
    assert sorted(listed - actual) == [], "README tree lists files that do not exist"
