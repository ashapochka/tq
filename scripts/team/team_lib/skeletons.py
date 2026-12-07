"""The texts a core copy writes for the adopting project: skeletons and empty run records (ADR-41).

The fixed texts are constants here, so the project-term check reads them like any core code.
"""

import re
from itertools import takewhile

from team_lib import kinds, repo_map

TO_FILL_IN = "to fill in"

PROFILE_TITLE = "# Team profile"
PROFILE_INTRO = (
    "The facts about this project that the team core reads. Fill in each section; the\n"
    "Scripts section names one script for each label the harvest reads."
)
SCRIPTS_SECTION = "## Scripts"

MAP_TITLE = "# Repository map"
MAP_INTRO = (
    "Where everything in this repository lives. An entry is one line: a dash, the path in\n"
    "backticks, the key tag in round brackets, a colon and a short description. A key tag\n"
    "reads key: NAME, or keys: NAME, NAME when the path has several; a sub-entry is indented\n"
    "by two spaces. The table below fixes the keys and how many paths each one has."
)
TEAM_CORE_HEADING = "## Team core"
TO_FILL_HEADING = "## To fill in"

_ENTRY_PATH = re.compile(r"^( *)- `([^`]+)`")


def profile_skeleton(source_profile: str) -> str:
    """A profile with the source's `## ` sections in order, each left to fill in."""
    lines = [PROFILE_TITLE, "", PROFILE_INTRO]
    for line in source_profile.splitlines():
        if not line.startswith("## "):
            continue
        lines += ["", line.rstrip(), ""]
        if line.rstrip() == SCRIPTS_SECTION:
            lines += [f"- {label}: {TO_FILL_IN}" for label in kinds.SCRIPT_LABELS]
        else:
            lines.append(f"- {TO_FILL_IN}")
    return "\n".join(lines) + "\n"


def _keys_section(text: str) -> list[str]:
    """The lines of the `## Keys` section, heading included, without trailing blank lines."""
    lines: list[str] = []
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Keys"
        if inside:
            lines.append(line.rstrip())
    while lines and not lines[-1]:
        lines.pop()
    return lines


def _is_carried(path: str, written: list[str]) -> bool:
    """A written path, or a folder under a written root that holds a written path."""
    if path in written:
        return True
    roots = [one for one in written if one.endswith("/")]
    under_a_root = any(path.startswith(root) for root in roots)
    return under_a_root and path.endswith("/") and any(one.startswith(path) for one in written)


def _descriptions(text: str) -> dict[str, str]:
    """The third cell of each row of the `## Keys` table, by key."""
    rows = (line.strip().strip("|").split("|") for line in _keys_section(text) if line[:1] == "|")
    cells = [[cell.strip() for cell in row] for row in rows]
    return {row[0]: row[2] if len(row) > 2 else "" for row in cells}


def map_skeleton(source_text: str, written: list[str]) -> str:
    """A map with the key table, the source's entries for the written paths, and the keys left.

    ``written`` holds the relative paths the copy writes and the folder roots of the keys it
    carries; an entry is carried when its path is one of them or lies under a written folder.
    """
    carried: list[str] = []
    ancestors: list[tuple[int, int | None]] = []  # (indent, shift when carried, else None)
    for line in source_text.splitlines():
        entry = _ENTRY_PATH.match(line)
        if not entry:
            continue
        indent = len(entry.group(1))
        while ancestors and ancestors[-1][0] >= indent:
            ancestors.pop()
        parent_shift = ancestors[-1][1] if ancestors else None
        if not _is_carried(entry.group(2), written):
            ancestors.append((indent, None))
            continue
        # Under a carried parent the entry moves with it; else it becomes a top-level entry.
        shift = indent if parent_shift is None else parent_shift
        ancestors.append((indent, shift))
        carried.append(line.rstrip()[shift:])
    carried_keys = repo_map.map_keys("\n".join(carried))
    described = _descriptions(source_text)
    missing = [
        f"- {key} ({count}): {described.get(key, '')}"
        for key, count in repo_map.key_table(source_text).items()
        if key not in carried_keys
    ]
    parts = [
        [MAP_TITLE, "", MAP_INTRO, ""],
        [*_keys_section(source_text), ""],
        [TEAM_CORE_HEADING, "", *carried, ""],
        [TO_FILL_HEADING, "", *missing],
    ]
    return "\n".join(line for part in parts for line in part) + "\n"


def empty_record(name: str, text: str) -> str:
    """The empty form of a run record: a CSV's header, a log's heading, or nothing."""
    if name.endswith(".csv"):
        return "".join(f"{line}\n" for line in text.splitlines()[:1])
    if name.endswith(".md"):
        head = takewhile(lambda line: not line.startswith("## "), text.splitlines(keepends=True))
        return "".join(head)
    return ""
