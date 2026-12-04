"""Checks that the package tree in the README matches the files under ``src/tq``.

The README "Architecture" section is the single human-readable copy of the
tree, so it must list every module and nothing that does not exist.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src" / "tq"
README = ROOT / "README.md"

_ENTRY = re.compile(r"^(?P<indent> *)(?P<name>\w+\.py|\w+/)(?:\s|$)")
_INDENT_STEP = 2


def tree_paths(text: str) -> set[str]:
    """Read the file paths listed in the README tree, relative to ``src/tq``.

    The tree is the first fenced block that starts with a ``src/tq/`` line. A
    line is an entry only when its first word is a ``name.py`` file or a
    ``name/`` folder and it sits exactly one level (two spaces) inside the
    folder above it; any other line, such as a wrapped description, is
    ignored.

    Args:
        text: The whole README text.

    Returns:
        Slash-separated paths of files, such as ``domain/due/dates.py``.
        Folders are not included.

    Raises:
        ValueError: If the README has no tree block.
    """
    lines = _tree_block(text)
    folders: list[tuple[int, str]] = []
    found: set[str] = set()
    for line in lines[1:]:
        match = _ENTRY.match(line)
        if match is None:
            continue
        indent = len(match["indent"])
        outer = [folder for folder in folders if folder[0] < indent]
        expected = outer[-1][0] + _INDENT_STEP if outer else _INDENT_STEP
        if indent != expected:
            continue  # a wrapped description line, not a tree level
        folders = outer
        prefix = "".join(name for _, name in folders)
        name = match["name"]
        if name.endswith("/"):
            folders.append((indent, name))
        else:
            found.add(prefix + name)
    return found


def _tree_block(text: str) -> list[str]:
    """Return the lines of the fenced block whose first line is ``src/tq/``."""
    block: list[str] | None = None
    for line in text.splitlines():
        if block is None:
            if line.startswith("src/tq/"):
                block = [line]
        elif line.startswith("```"):
            return block
        else:
            block.append(line)
    raise ValueError("README has no src/tq/ tree block")


def source_paths(root: Path) -> set[str]:
    """List the Python files under ``root`` as slash-separated relative paths."""
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*.py")
        if "__pycache__" not in path.parts
    }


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


def test_readme_tree_lists_every_source_file_and_nothing_else() -> None:
    listed = tree_paths(README.read_text(encoding="utf-8"))
    actual = source_paths(SRC)
    assert sorted(actual - listed) == [], "files missing from the README tree"
    assert sorted(listed - actual) == [], "README tree lists files that do not exist"
