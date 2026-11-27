"""Shared helpers for the tests of the agent team's files (agents, skills, roster, profile)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / ".claude" / "agents"
TOP_KEY = re.compile(r"^([A-Za-z][A-Za-z0-9_]*):(.*)$")


def frontmatter_block(text: str) -> str:
    """Return the text between a Markdown file's opening and closing ``---`` lines."""
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return ""
    return "\n".join(lines[1 : lines.index("---", 1)])


def frontmatter(text: str) -> dict[str, str]:
    """Return the top-level keys of a Markdown file's YAML frontmatter."""
    keys: dict[str, str] = {}
    for line in frontmatter_block(text).splitlines():
        match = TOP_KEY.match(line)
        if match:
            keys[match.group(1)] = match.group(2).strip()
    return keys
