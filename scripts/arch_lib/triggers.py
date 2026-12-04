"""Decide from a set of changes whether a change is structural enough for a review.

Pure functions over plain data: ``changes`` is a list of ``(status, path)`` with
status ``A``, ``D`` or ``M`` (as in ``git diff --name-status``), and the changed
lines of each file are strings starting with ``+`` or ``-`` (as in a unified diff).
A dependency change in ``pyproject.toml`` is read from its old and new text, not from
its changed lines. The script that calls git builds these inputs; nothing here runs git.
"""

import re
import tomllib
from typing import Any

from arch_lib.source import layer_of

_SOURCE = re.compile(r"^src/tq/.+\.py$")
_IMPORT = re.compile(r"^\+\s*(?:from (tq[\w.]*) import|import (tq[\w.]*))")
_SCHEMA_VERSION = re.compile(r"^[+-]SCHEMA_VERSION\s*=")
_SCHEMA_FILE = "src/tq/storage/schema.py"


def _dependency_settings(text: str) -> list[Any]:
    table = tomllib.loads(text)
    project = table.get("project", {})
    if not isinstance(project, dict):
        raise ValueError("pyproject.toml: project is not a table")
    return [
        project.get("dependencies"),
        project.get("optional-dependencies"),
        project.get("requires-python"),
        table.get("dependency-groups"),
    ]


def dependencies_changed(old: str, new: str) -> bool:
    """Tell whether the dependency settings of two ``pyproject.toml`` texts differ.

    Compares ``project.dependencies``, ``project.optional-dependencies``,
    ``project.requires-python`` and ``dependency-groups``. A text that is not
    TOML, or whose ``project`` is not a table, counts as changed, so the check
    fails safe.
    """
    try:
        return _dependency_settings(old) != _dependency_settings(new)
    except ValueError:  # tomllib.TOMLDecodeError is a ValueError
        return True


def _module_layer(path: str) -> str:
    name = path.removesuffix(".py").removeprefix("src/").replace("/", ".")
    return layer_of(name.removesuffix(".__init__"))


def _import_triggers(path: str, lines: list[str]) -> list[str]:
    own = _module_layer(path)
    found = []
    for line in lines:
        match = _IMPORT.match(line)
        if match is None:
            continue
        target = layer_of(match[1] or match[2])
        if target not in ("root", own):
            found.append(f"TRIGGER: cross-layer import added: {path}: {line[1:].strip()}")
    return found


def structural_triggers(
    changes: list[tuple[str, str]],
    diff_lines: dict[str, list[str]],
    pyproject: tuple[str, str],
) -> list[str]:
    """List the reasons a change is structural, one ``TRIGGER:`` line each.

    Args:
        changes: ``(status, path)`` pairs, in the order the lines should appear.
        diff_lines: For each path, its changed lines, each starting with ``+`` or ``-``;
            not read for ``pyproject.toml``.
        pyproject: The old and new text of ``pyproject.toml``.

    Returns:
        A line per reason: a module added or removed under ``src/tq``, an added
        import across layers, a dependency change in ``pyproject.toml``, or a
        change to ``SCHEMA_VERSION``. Empty when the change is not structural.
    """
    found = []
    for status, path in changes:
        lines = diff_lines.get(path, [])
        if status in ("A", "D") and _SOURCE.match(path):
            found.append(f"TRIGGER: module {'added' if status == 'A' else 'removed'}: {path}")
        if status in ("A", "M") and _SOURCE.match(path):
            found += _import_triggers(path, lines)
        if path == "pyproject.toml" and dependencies_changed(*pyproject):
            found.append("TRIGGER: dependency change in pyproject.toml")
        if path == _SCHEMA_FILE and any(_SCHEMA_VERSION.match(line) for line in lines):
            found.append("TRIGGER: schema version changed")
    return found


def parse_diff(text: str) -> dict[str, list[str]]:
    """Split a unified diff into the changed lines of each file.

    Header lines are read only between ``diff --git`` and the first ``@@``, so a
    changed line that starts with ``--`` is not mistaken for a file header.
    """
    files: dict[str, list[str]] = {}
    current = old = ""
    in_header = False
    for line in text.splitlines():
        if line.startswith("diff --git"):
            in_header, current, old = True, "", ""
        elif in_header and line.startswith("--- "):
            old = line[6:] if line.startswith("--- a/") else ""
        elif in_header and line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else old
            files.setdefault(current, [])
        elif line.startswith("@@"):
            in_header = False
        elif not in_header and current and line[:1] in ("+", "-"):
            files[current].append(line)
    return files
