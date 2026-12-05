"""The team-profile checker: read ``docs/team/profile.md`` and list what is wrong with it.

Two test files use it: ``tests/records/unit/test_team_profile.py`` runs it on samples, and
``tests/shared/unit/test_structure_map_shared.py`` runs it on the real profile.
The profile holds seven sections and no paths of its own to find things by: where things
live is the map's, ``STRUCTURE.md`` (ADR-37 rule 7).
Nothing here reads a project file until a test calls a function.
"""

import re
from pathlib import Path

from support.team_files import ROOT

PROFILE = ROOT / "docs" / "team" / "profile.md"
PROFILE_SECTIONS = (
    "Product",
    "Running safely",
    "Gates",
    "Scripts",
    "Build and environment",
    "Notices",
    "Test layers",
)
BACKTICKED = re.compile(r"`([^`]+)`")
SCRIPT = re.compile(r"\bscripts/[\w/]+\.py\b")


def sections(text: str) -> dict[str, list[str]]:
    """Return each ``## `` section's bullet lines."""
    found: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            found[current] = []
        elif current is not None and line.startswith("- "):
            found[current].append(line[2:])
    return found


def profile_problems(text: str, root: Path) -> list[str]:
    """Missing or unexpected sections, and scripts named by the profile that do not exist."""
    parts = sections(text)
    problems = [f"missing section '{name}'" for name in PROFILE_SECTIONS if name not in parts]
    problems += [f"unexpected section '{name}'" for name in parts if name not in PROFILE_SECTIONS]
    for line in parts.get("Scripts", []):
        scripts = SCRIPT.findall(line)
        if not scripts:
            problems.append(f"a Scripts entry names no script file: {line}")
        for script in scripts:
            if not (root / script).is_file():
                problems.append(f"script does not exist: {script}")
    return problems


def profile_text() -> str:
    return PROFILE.read_text(encoding="utf-8")
