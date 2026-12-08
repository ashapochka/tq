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


NAME_FORM = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
XML_TAG = re.compile(r"<[A-Za-z/!?][^>]*>")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def skill_folder_files(folder: Path) -> dict[str, str]:
    """Every file under the folder, keyed by its POSIX path relative to it, with its text."""
    return {
        path.relative_to(folder).as_posix(): path.read_text(encoding="utf-8", errors="replace")
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def skill_body_lines(text: str) -> int:
    """The number of lines after the frontmatter of a ``SKILL.md``."""
    lines = text.splitlines()
    if frontmatter_block(text) == "":
        return len(lines)
    return len(lines) - lines.index("---", 1) - 1


def skill_frontmatter_problems(name: str, text: str) -> list[str]:
    """The problems of a ``SKILL.md``'s name, description and body length."""
    keys = frontmatter(text)
    description = keys.get("description", "")
    form = keys.get("name", "")
    checks = [
        (
            len(form) > 64 or not NAME_FORM.fullmatch(form),
            "name is not lowercase letters, digits and single hyphens of at most 64 characters",
        ),
        (len(description) > 1024, "description over 1,024 characters"),
        (bool(XML_TAG.search(description)), "description has an XML tag"),
        (
            not any(s.startswith("Use ") for s in SENTENCE_END.split(description)),
            "description does not say when to use the skill",
        ),
        (skill_body_lines(text) >= 500, "body of 500 lines or more"),
    ]
    return [f"{name}: {what}" for broken, what in checks if broken]


def skill_reference_problems(name: str, files: dict[str, str]) -> list[str]:
    """The problems of the files of a skill folder: depth, naming, contents, second level."""
    paths = sorted(files)
    problems = [f"{name}: {p} is not one level deep" for p in paths if "/" in p]
    refs = [p for p in paths if "/" not in p and p.endswith(".md") and p != "SKILL.md"]
    problems += [
        f"{name}: {r} is not named in SKILL.md"
        for r in refs
        if not names_file(files["SKILL.md"], r)
    ]
    problems += [
        f"{name}: {r} is over 100 lines and has no table of contents"
        for r in refs
        if len(files[r].splitlines()) > 100 and not has_contents(files[r])
    ]
    problems += [
        f"{name}: {r} names {o}, a second level of reference"
        for r in refs
        for o in refs
        if o != r and names_file(files[r], o)
    ]
    return problems


def has_contents(text: str) -> bool:
    """Whether a ``Contents:`` line or a ``## Contents`` heading is within the first 20 lines."""
    return any(line.startswith(("Contents:", "## Contents")) for line in text.splitlines()[:20])


def names_file(text: str, file_name: str) -> bool:
    """Whether the text names the file as a whole name, not inside a longer one."""
    name = re.escape(file_name)
    return (
        re.search(rf"(?<![A-Za-z0-9_/-]){name}(?![A-Za-z0-9_-]|\.[A-Za-z0-9_-])", text) is not None
    )


def skill_standard_problems(name: str, files: dict[str, str]) -> list[str]:
    """The problems of one skill against the standard in ``skill-authoring``."""
    return skill_frontmatter_problems(name, files["SKILL.md"]) + skill_reference_problems(
        name, files
    )
