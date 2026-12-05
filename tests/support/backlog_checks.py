"""The BACKLOG.md checker: parse the backlog and list what is wrong with it.

Two test files use it: ``tests/records/unit/test_backlog.py`` runs it on samples, and
``tests/shared/unit/test_backlog_shared.py`` runs it on the real file and the code's markers.
Nothing here reads a project file until a test calls a function.
"""

import re
from dataclasses import dataclass, field
from datetime import date

from support.commit_hashes import CommitExists, commits_problem, git_commit_exists

KINDS = {"spec", "code", "tooling", "decision", "feature", "data"}
SECTIONS = ("Open", "Done")
REQUIRED = {
    "Open": ("kind", "trigger", "origin", "why", "added", "estimate"),
    "Done": ("kind", "closed", "date"),
}
KNOWN_FIELDS = {*REQUIRED["Open"], *REQUIRED["Done"], "commits"}
ESTIMATE = re.compile(r"(?:small|medium|large), \$(\d+)-(\d+), (\d+)-(\d+) min(?:; \S.*)?")
ESTIMATE_EXAMPLE = "medium, $12-22, 25-50 min"
COMMITS_EXEMPT = frozenset(
    {
        "B-06", "B-12", "B-17", "B-18", "B-22", "B-23", "B-24", "B-25", "B-26", "B-27",
        "B-28", "B-29", "B-30", "B-33", "B-37", "B-38", "B-39", "B-41", "B-43",
        "B-05", "B-10", "B-34", "B-44",
    }
)  # fmt: skip
"""The Done items closed before the ``commits`` rule (L-30): they have no commits line.

The set is frozen: a newly closed item is never added to it.
"""
NO_WORK_TEXT = "no work in this repository"
"""What a dropped item's reason says when it took no work here, so it needs no commits."""
ITEM = re.compile(r"^### (?P<id>\S+)\s+(?P<title>.+)$")
ITEM_ID = re.compile(r"^B-\d{2,}$")
FIELD = re.compile(r"^- (?P<key>[a-z]+): ?(?P<value>.*)$")
TODO = re.compile(r"\b(TODO|FIXME|XXX)\b(?:\((?P<id>[^)]*)\))?")


@dataclass
class Item:
    """One backlog entry: where it sits, its ID and title, its fields, its line number."""

    section: str
    id: str
    title: str
    line: int
    fields: dict[str, str] = field(default_factory=dict)


def parse(text: str) -> tuple[list[Item], list[str]]:
    """Read the backlog text into items, and report structural problems.

    Args:
        text: The whole BACKLOG.md text.

    Returns:
        The items found under ``## Open`` and ``## Done``, and a list of
        problems with the structure itself (unknown sections, items outside a
        section, a missing section).
    """
    items: list[Item] = []
    problems: list[str] = []
    seen_sections: list[str] = []
    section = ""
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            section = line[3:].strip()
            seen_sections.append(section)
            if section not in SECTIONS:
                problems.append(f"line {number}: unknown section '## {section}'")
        elif ITEM.match(line):
            match = ITEM.match(line)
            assert match is not None
            if section not in SECTIONS:
                problems.append(f"line {number}: item {match['id']} is outside Open and Done")
            else:
                items.append(Item(section, match["id"], match["title"], number))
        elif items and FIELD.match(line) and items[-1].line < number:
            match = FIELD.match(line)
            assert match is not None
            items[-1].fields[match["key"]] = match["value"].strip()
    problems += [f"missing section '## {name}'" for name in SECTIONS if name not in seen_sections]
    return items, problems


def _iso_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _estimate_ok(value: str) -> bool:
    """Say whether an estimate has a size, a cost range and a time range, each low <= high."""
    match = ESTIMATE.fullmatch(value)
    if match is None:
        return False
    cost_low, cost_high, time_low, time_high = (int(part) for part in match.groups())
    return cost_low <= cost_high and time_low <= time_high


def _closed_problem(value: str, archived: list[str]) -> str | None:
    """Return what is wrong with a ``closed`` value, or ``None`` if it is fine."""
    if value.startswith("dropped:"):
        return None if value[len("dropped:") :].strip() else "'dropped:' needs a reason"
    match = re.fullmatch(r"change (\S+)", value)
    if match is None:
        return "must be 'change <name>' or 'dropped: <reason>'"
    if not any(name == match[1] or name.endswith("-" + match[1]) for name in archived):
        return f"no archived change named '{match[1]}'"
    return None


def check_item(
    item: Item,
    archived: list[str],
    commit_exists: CommitExists = git_commit_exists,
    exempt: frozenset[str] = COMMITS_EXEMPT,
) -> list[str]:
    """List the problems with one item's ID and fields."""
    where = f"{item.id} (line {item.line})"
    problems = []
    if not ITEM_ID.match(item.id):
        problems.append(f"{where}: ID must look like B-01")
    for key in REQUIRED[item.section]:
        if not item.fields.get(key):
            problems.append(f"{where}: missing '{key}'")
    problems += [
        f"{where}: unknown field '{key}'" for key in item.fields if key not in KNOWN_FIELDS
    ]
    kind = item.fields.get("kind")
    if kind and kind not in KINDS:
        problems.append(f"{where}: kind '{kind}' is not one of {sorted(KINDS)}")
    for key in ("added", "date"):
        if item.fields.get(key) and not _iso_date(item.fields[key]):
            problems.append(f"{where}: '{key}' must be a date like 2026-11-24")
    estimate = item.fields.get("estimate")
    if estimate and not _estimate_ok(estimate):
        problems.append(f"{where}: estimate must look like '{ESTIMATE_EXAMPLE}'")
    return problems + _section_problems(item, where, archived, commit_exists, exempt)


def _section_problems(
    item: Item, where: str, archived: list[str], commit_exists: CommitExists, exempt: frozenset[str]
) -> list[str]:
    """Problems that depend on the section: open triggers, done closing notes and commits."""
    if item.section == "Open":
        problems = []
        trigger = item.fields.get("trigger", "")
        if trigger and trigger.lower().strip(". ") == "someday":
            problems.append(f"{where}: a trigger must say when to act, not 'someday'")
        if "commits" in item.fields:
            problems.append(f"{where}: 'commits' belongs on a Done item, not an Open one")
        return problems
    problems = []
    closed = item.fields.get("closed")
    problem = _closed_problem(closed, archived) if closed else None
    if problem:
        problems.append(f"{where}: closed {problem}")
    dropped = bool(closed) and closed.startswith("dropped:")
    if "commits" in item.fields:
        commits = commits_problem(item.fields["commits"], commit_exists)
        if commits:
            problems.append(f"{where}: commits {commits}")
    elif not (dropped and NO_WORK_TEXT in closed) and item.id not in exempt:
        problems.append(
            f"{where}: a Done item needs 'commits' (L-30), "
            f"or a dropped reason saying '{NO_WORK_TEXT}'"
        )
    return problems


def check_backlog(
    text: str,
    archived: list[str],
    commit_exists: CommitExists = git_commit_exists,
    exempt: frozenset[str] = COMMITS_EXEMPT,
) -> tuple[list[str], set[str]]:
    """Check the whole backlog.

    Args:
        text: The BACKLOG.md text.
        archived: Names of the folders under ``openspec/changes/archive``.
        commit_exists: Says whether a hash names a commit; replaced in sample tests.
        exempt: IDs of Done items that may have no ``commits`` line.

    Returns:
        The problems found, and the IDs of the open items.
    """
    items, problems = parse(text)
    ids = [item.id for item in items]
    problems += [f"duplicate ID {name}" for name in sorted({i for i in ids if ids.count(i) > 1})]
    for item in items:
        problems += check_item(item, archived, commit_exists, exempt)
    return problems, {item.id for item in items if item.section == "Open"}


def todo_problems(files: dict[str, str], open_ids: set[str]) -> list[str]:
    """List TODO, FIXME and XXX markers that do not name an open backlog item.

    Args:
        files: File name mapped to its text.
        open_ids: IDs of the open items.

    Returns:
        One problem per marker without an ID, or with an ID that is not open.
    """
    problems = []
    for name, text in files.items():
        for number, line in enumerate(text.splitlines(), 1):
            for match in TODO.finditer(line):
                where = f"{name}:{number}: {match[1]}"
                if match["id"] is None:
                    problems.append(f"{where} has no ID; write {match[1]}(B-nn)")
                elif match["id"] not in open_ids:
                    problems.append(f"{where}({match['id']}) is not an open backlog item")
    return problems
