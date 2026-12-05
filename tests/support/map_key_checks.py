"""The map's key checks: the key table, FT-1 (key soundness) and FT-2 (core citations), ADR-37.

They call the reader ``scripts/team_lib/repo_map.py``, so a test that uses them reads the
tooling area: ``tests/tooling/unit/team/test_structure_keys.py`` runs them on samples and
``tests/shared/unit/test_structure_map_shared.py`` on the repository.
"""

import re
from pathlib import Path

from team_lib.repo_map import map_keys

ENTRY = re.compile(r"^(?:  )?- `([^`]+)`")
MAP_CITATION = re.compile(r"\((?:[^()]*[;,] )?map: ([^)]*)\)")
PROFILE_PATHS_WORDING = re.compile(r"profile(?:: |'s )Paths|docs/team/profile\.md` \(Paths")


def key_table(text: str) -> dict[str, str]:
    """The ``## Keys`` table of the map: each key with its count cell (``one`` or ``many``)."""
    table: dict[str, str] = {}
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Keys"
        elif inside and line.startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] != "Key" and not set(cells[0]) <= set("-: "):
                table[cells[0]] = cells[1]
    return table


def _entry_lines(text: str) -> list[str]:
    """The path of every entry line of the map, top-level or indented, as written."""
    paths: list[str] = []
    for line in text.splitlines():
        match = ENTRY.match(line)
        if match:
            paths.append(match.group(1))
    return paths


def key_problems(text: str, root: Path) -> list[str]:
    """FT-1: what is wrong with the map's keys (ADR-37 rules 2 to 5)."""
    try:
        keys = map_keys(text)
    except ValueError as error:
        return [str(error)]
    table = key_table(text)
    problems = [
        f"key '{key}' is not in the key table" for key in sorted(keys.keys() - table.keys())
    ]
    problems += [
        f"key '{key}' is carried by no entry" for key in sorted(table.keys() - keys.keys())
    ]
    for key, count in sorted(table.items()):
        found = len(keys.get(key, ()))
        if count not in ("one", "many"):
            problems.append(f"key '{key}': count must be one or many, not '{count}'")
        elif count == "one" and found > 1:
            problems.append(f"key '{key}': a one key has exactly one entry, found {found}")
    seen: set[str] = set()
    for path in _entry_lines(text):
        if path.rstrip("/") in seen:
            problems.append(f"path has two entry lines: {path}")
        seen.add(path.rstrip("/"))
    for key, paths in sorted(keys.items()):
        problems += [
            f"key '{key}': path does not exist: {path}"
            for path in paths
            if not (root / path).exists()
        ]
    return problems


def citation_problems(text: str, keys: set[str]) -> list[str]:
    """FT-2 for one core file: a ``(map: KEY)`` key not in ``keys``, and the old Paths wording."""
    problems: list[str] = []
    for cited in MAP_CITATION.findall(text):
        problems += [
            f"cites the map key '{key}', which is not in the key table"
            for key in cited.split(", ")
            if key not in keys
        ]
    problems += [
        f"says '{wording}': where things live is the map's"
        for wording in PROFILE_PATHS_WORDING.findall(text)
    ]
    return problems


def entry_paths(text: str) -> set[str]:
    """Every path the map has an entry line for, indented ones too, without a trailing slash."""
    return {path.rstrip("/") for path in _entry_lines(text)}
