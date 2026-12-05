"""Checks that the package tree in the README matches the files under ``src/tq``.

The README "Architecture" section is the single human-readable copy of the
tree, so it must list every module and nothing that does not exist. The reader is in
``tests/support/readme_tree.py``; this file tests it on samples, and
``tests/shared/unit/test_readme_tree_shared.py`` runs it on the real README.
"""

from pathlib import Path

import pytest

from support.readme_tree import source_paths, tree_paths

SAMPLE = """\
Intro text.

```
src/tq/
  __init__.py          the name
  cli.py               arguments, printing,
                       and exit codes
  render.py            text builders (format_due,
                       helper.py is only mentioned here)
  domain/              rules
    task.py              Task
    due/                 parsing
      dates.py             date forms
  storage/
    paths.py             locations
```
"""


def test_tree_paths_reads_files_and_nesting() -> None:
    assert tree_paths(SAMPLE) == {
        "__init__.py",
        "cli.py",
        "render.py",
        "domain/task.py",
        "domain/due/dates.py",
        "storage/paths.py",
    }


def test_tree_paths_ignores_wrapped_description_lines() -> None:
    paths = tree_paths(SAMPLE)
    assert "helper.py" not in paths
    assert not any("exit" in path for path in paths)


def test_tree_paths_returns_to_the_outer_folder() -> None:
    assert "storage/paths.py" in tree_paths(SAMPLE)
    assert "domain/storage/paths.py" not in tree_paths(SAMPLE)


def test_tree_paths_rejects_a_readme_without_a_tree() -> None:
    with pytest.raises(ValueError, match="tree block"):
        tree_paths("```\nno tree here\n```\n")


def test_source_paths_lists_nested_python_files(tmp_path: Path) -> None:
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "__pycache__").mkdir()
    (tmp_path / "a.py").write_text("")
    (tmp_path / "pkg" / "b.py").write_text("")
    (tmp_path / "pkg" / "__pycache__" / "b.cpython.py").write_text("")
    (tmp_path / "notes.txt").write_text("")
    assert source_paths(tmp_path) == {"a.py", "pkg/b.py"}
