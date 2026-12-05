"""The README package-tree reader: the files the tree lists and the files under a folder.

Two test files use it: ``tests/records/unit/test_readme_tree.py`` runs it on samples, and
``tests/shared/unit/test_readme_tree_shared.py`` runs it on the real README and ``src/tq``.
Nothing here reads a project file until a test calls a function.
"""

import re
from pathlib import Path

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
