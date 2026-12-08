"""Shared helpers for the tests of the agent team's files (agents, skills, roster, profile)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / ".claude" / "agents"
TOP_KEY = re.compile(r"^([A-Za-z][A-Za-z0-9_]*):(.*)$")
SKILL_PATH = re.compile(r"\.claude/skills/([a-z0-9-]+)/SKILL\.md")


LIFECYCLE = ROOT / ".claude" / "skills" / "change-lifecycle"
PHASE_ROW = re.compile(r"^\|[^|]*\|\s*`([^`]+\.md)`\s*\|")


def phase_files_section(core: str) -> str:
    """The text of the core's ``## Phase files`` section, or "" when it has none."""
    if "\n## Phase files" not in core:
        return ""
    return core.split("\n## Phase files", 1)[1].split("\n## ", 1)[0]


def phase_file_names(core: str) -> list[str]:
    """The file names in the second column of the core's Phase files table, in table order."""
    names: list[str] = []
    for line in phase_files_section(core).splitlines():
        match = PHASE_ROW.match(line)
        if match and match.group(1) not in names:
            names.append(match.group(1))
    return names


def lifecycle_text() -> str:
    """``SKILL.md`` followed by each phase file, in the order the Phase files table lists them."""
    core = (LIFECYCLE / "SKILL.md").read_text(encoding="utf-8")
    parts = [core]
    for name in phase_file_names(core):
        path = LIFECYCLE / name
        if path.is_file():
            parts.append(path.read_text(encoding="utf-8"))
    return "\n".join(parts)


def skills_read_by_path(text: str) -> list[str]:
    """The names ``<n>`` of every ``.claude/skills/<n>/SKILL.md`` in a body, first seen first."""
    names: list[str] = []
    for name in SKILL_PATH.findall(text):
        if name not in names:
            names.append(name)
    return names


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
