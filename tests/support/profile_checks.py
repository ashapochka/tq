"""The team-profile checker: read ``docs/team/profile.md`` and list what is wrong with it.

Two test files use it: ``tests/records/unit/test_team_profile.py`` runs it on samples, and
``tests/shared/unit/test_team_profile_shared.py`` runs it on the real profile.
Nothing here reads a project file until a test calls a function.
"""

import re
from pathlib import Path

from support.team_files import ROOT

PROFILE = ROOT / "docs" / "team" / "profile.md"
PROFILE_SECTIONS = ("Product", "Running safely", "Gates", "Paths", "Scripts", "Test layers")
BACKTICKED = re.compile(r"`([^`]+)`")
SCRIPT = re.compile(r"\bscripts/[\w/]+\.py\b")
WATCHED_KEY = "watched at G2 (maker edits listed, B-37)"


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
    """Missing sections, and paths or scripts named by the profile that do not exist."""
    parts = sections(text)
    problems = [f"missing section '{name}'" for name in PROFILE_SECTIONS if name not in parts]
    for line in parts.get("Paths", []):
        for value in BACKTICKED.findall(line):
            if not (root / value).exists():
                problems.append(f"path does not exist: {value}")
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


def watched_paths(text: str) -> list[str]:
    """The backticked paths of the Paths line that starts with the watched-at-G2 key."""
    for line in sections(text).get("Paths", []):
        if line.startswith(f"{WATCHED_KEY}: "):
            return BACKTICKED.findall(line.partition(": ")[2])
    return []
