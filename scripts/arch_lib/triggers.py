"""Decide from a set of changes whether a change is structural enough for a review.

Pure functions over plain data: ``changes`` is a list of ``(status, path)`` with
status ``A``, ``D`` or ``M`` (as in ``git diff --name-status``), and the changed
lines of each file are strings starting with ``+`` or ``-`` (as in a unified diff).
The script that calls git builds these inputs; nothing here runs git.
"""

import re

from arch_lib.source import layer_of

_SOURCE = re.compile(r"^src/tq/.+\.py$")
_IMPORT = re.compile(r"^\+\s*(?:from (tq[\w.]*) import|import (tq[\w.]*))")
_DEPENDENCY = re.compile(
    r'^[+-]\s*(?:"[A-Za-z0-9_.\[\]-]+[^"]*",?\s*$|(?:dependencies|requires-python)\s*=)'
)
_SCHEMA_VERSION = re.compile(r"^[+-]SCHEMA_VERSION\s*=")
_SCHEMA_FILE = "src/tq/storage/schema.py"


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
    changes: list[tuple[str, str]], diff_lines: dict[str, list[str]]
) -> list[str]:
    """List the reasons a change is structural, one ``TRIGGER:`` line each.

    Args:
        changes: ``(status, path)`` pairs, in the order the lines should appear.
        diff_lines: For each path, its changed lines, each starting with ``+`` or ``-``.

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
        if path == "pyproject.toml" and any(_DEPENDENCY.match(line) for line in lines):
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
