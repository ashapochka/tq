"""The lessons-record checker (ADR-20, ADR-30), shared by two test files.

``tests/records/unit/test_team_docs.py`` runs it on samples;
``tests/shared/unit/test_team_docs_shared.py`` runs it on the real record, reading the
project-instructions path through the repository map's reader.
Nothing here reads a project file until a test calls a function.
"""

import re
from pathlib import Path

BACKTICKED = re.compile(r"`([^`]+)`")
LESSON_HEADING = re.compile(r"^## L-(\d\d) (.+)$")
LESSON_FIELDS = ("kind", "status", "since", "evidence", "applied in")
LESSON_FIELDS_WITH_OUTSIDE = (*LESSON_FIELDS[:-1], "outside skills", LESSON_FIELDS[-1])
LESSON_FIELD_ORDERS = (LESSON_FIELDS, LESSON_FIELDS_WITH_OUTSIDE)
LESSON_KINDS = ("lesson", "practice", "user-correction")
LESSON_FIELD = re.compile(r"^- ([a-z ]+):(?: (.*))?$")
LESSON_SUBITEM = re.compile(r"^  - (core|adapter): (.+)$")
RETRO_NUMBER = re.compile(r"^## R-(\d\d) ", re.MULTILINE)
OUTSIDE_SKILLS = re.compile(r"(authority|enforced|always-on): (\S.*)")
SKILL_PATH = re.compile(r"\.claude/skills/[a-z0-9-]+/SKILL\.md")
ROSTER_PATH = "docs/team/roster.md"
FIELDS_MESSAGE = (
    "fields must be kind, status, since, evidence, optionally outside skills, "
    "then applied in, in this order"
)


def last_retro_number(retro_log: str) -> int:
    """The highest ``## R-nn`` heading number of the retro log; 0 when there is none."""
    return max((int(n) for n in RETRO_NUMBER.findall(retro_log)), default=0)


def lesson_entries(text: str) -> tuple[list[tuple[int, list[str]]], list[str]]:
    """Split the record at its entry headings; return (number, lines) pairs and problems."""
    entries: list[tuple[int, list[str]]] = []
    problems: list[str] = []
    current: list[str] | None = None
    for line in text.splitlines():
        match = LESSON_HEADING.match(line)
        if match:
            current = []
            entries.append((int(match[1]), current))
        elif line.startswith("## L-"):
            problems.append(f"bad entry heading: {line}")
            current = None
        elif line.startswith("## "):
            current = None
        elif current is not None and line.strip():
            current.append(line)
    return entries, problems


def lesson_status_problem(head: str, status: str, last_retro: int) -> str | None:
    trial = re.fullmatch(r"trial until R-(\d\d)", status)
    if trial:
        if int(trial[1]) <= last_retro:
            return f"{head}: trial is overdue (R-{trial[1]} is not after R-{last_retro:02d})"
        return None
    if status == "applied" or re.fullmatch(r"retired at R-\d\d: .+", status):
        return None
    return f"{head}: status must be applied, trial until R-nn or retired at R-nn: <why>"


def lesson_item_problems(head: str, items: list[str], root: Path) -> list[str]:
    problems = [] if items else [f"{head}: applied in needs at least one sub-item"]
    for item in items:
        match = LESSON_SUBITEM.match(item)
        if not match:
            problems.append(f"{head}: bad applied-in sub-item: {item}")
            continue
        paths = BACKTICKED.findall(match[2])
        if not paths or not (root / paths[0]).exists():
            problems.append(f"{head}: applied-in path does not exist: {paths[:1] or match[2]}")
        if match[1] == "adapter" and not re.search(r"; on a new project: \S", match[2]):
            problems.append(f"{head}: an adapter line needs '; on a new project: <how>'")
    return problems


def _item_paths(items: list[str], label: str) -> list[str]:
    """The first backticked path of each ``core:`` or ``adapter:`` sub-item with that label."""
    found = []
    for item in items:
        match = LESSON_SUBITEM.match(item)
        paths = BACKTICKED.findall(match[2]) if match and match[1] == label else []
        if paths:
            found.append(paths[0])
    return found


def lesson_outside_problems(
    head: str, status: str, outside: str | None, items: list[str], root: Path, instructions: str
) -> list[str]:
    """Check the ``outside skills`` field against the entry's sub-items (ADR-30)."""
    problems: list[str] = []
    has_skill = any(SKILL_PATH.fullmatch(p) for p in _item_paths(items, "core"))
    applied = status == "applied" or status.startswith("trial until ")
    if outside is None:
        if applied and not has_skill:
            problems.append(
                f"{head}: an applied lesson needs a core skill in applied in, or outside skills"
            )
        return problems
    if has_skill:
        problems.append(f"{head}: outside skills is given, but a core skill applies the lesson")
    match = OUTSIDE_SKILLS.fullmatch(outside)
    if not match:
        problems.append(
            f"{head}: outside skills must be authority, enforced or always-on, then ': <why>'"
        )
        return problems
    return problems + _reason_problems(head, match[1], match[2], items, root, instructions)


def _reason_problems(
    head: str, reason: str, why: str, items: list[str], root: Path, instructions: str
) -> list[str]:
    """Check what each reason of ``outside skills`` asks of the entry (rules 5 to 7)."""
    problems: list[str] = []
    if reason == "authority" and ROSTER_PATH not in _item_paths(items, "core"):
        problems.append(f"{head}: an authority lesson needs a core sub-item naming the roster")
    if reason == "enforced" and not any(
        not p.endswith(".md") and not Path(p).is_absolute() and (root / p).is_file()
        for p in BACKTICKED.findall(why)
    ):
        problems.append(
            f"{head}: an enforced lesson's why must name an existing checking file in backticks, "
            "not a Markdown file"
        )
    if reason == "always-on" and instructions not in _item_paths(items, "adapter"):
        problems.append(
            f"{head}: an always-on lesson needs an adapter sub-item naming the project instructions"
        )
    return problems


def lessons_problems(text: str, last_retro: int, root: Path, *, instructions: str) -> list[str]:
    """Return what is wrong with the lessons record (design part 7, ADR-30)."""
    entries, problems = lesson_entries(text)
    previous = 0
    seen: set[int] = set()
    for number, lines in entries:
        head = f"L-{number:02d}"
        if number in seen:
            problems.append(f"{head}: number is not unique")
        elif number < previous:
            problems.append(f"{head}: numbers must increase")
        seen.add(number)
        previous = max(previous, number)
        fields = [line for line in lines if not line.startswith("  ")]
        items = [line for line in lines if line.startswith("  ")]
        parsed = [LESSON_FIELD.match(line) for line in fields]
        keys = [m[1] for m in parsed if m]
        if tuple(keys) not in LESSON_FIELD_ORDERS or len(parsed) != len(keys):
            problems.append(f"{head}: {FIELDS_MESSAGE}")
            continue
        values = {m[1]: m[2] or "" for m in parsed if m}
        if values["kind"] not in LESSON_KINDS:
            problems.append(f"{head}: kind must be one of {LESSON_KINDS}")
        status = lesson_status_problem(head, values["status"], last_retro)
        problems += [status] if status else []
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}, .+", values["since"]):
            problems.append(f"{head}: since must be 'YYYY-MM-DD, <where>'")
        if values["applied in"] != "":
            problems.append(f"{head}: 'applied in:' has nothing after the colon")
        problems += lesson_item_problems(head, items, root)
        problems += lesson_outside_problems(
            head, values["status"], values.get("outside skills"), items, root, instructions
        )
    return problems
