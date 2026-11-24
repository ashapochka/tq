"""Checks that BACKLOG.md is well formed and that code TODOs point at open backlog items.

The backlog is the one list of deferred work. It only stays useful if every open
item says when to act (a trigger), IDs are never reused, finished items point at
the change that finished them, and no stray TODO lives only in a source file.
"""

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKLOG = ROOT / "BACKLOG.md"
ARCHIVE = ROOT / "openspec" / "changes" / "archive"
THIS_FILE = Path(__file__).resolve()

KINDS = {"spec", "code", "tooling", "decision", "feature", "data"}
SECTIONS = ("Open", "Done")
REQUIRED = {
    "Open": ("kind", "trigger", "origin", "why", "added"),
    "Done": ("kind", "closed", "date"),
}
KNOWN_FIELDS = {"kind", "trigger", "origin", "why", "added", "closed", "date"}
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


def check_item(item: Item, archived: list[str]) -> list[str]:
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
    return problems + _section_problems(item, where, archived)


def _section_problems(item: Item, where: str, archived: list[str]) -> list[str]:
    """Problems that depend on the section: open triggers, done closing notes."""
    if item.section == "Open":
        trigger = item.fields.get("trigger", "")
        if trigger and trigger.lower().strip(". ") == "someday":
            return [f"{where}: a trigger must say when to act, not 'someday'"]
        return []
    closed = item.fields.get("closed")
    problem = _closed_problem(closed, archived) if closed else None
    return [f"{where}: closed {problem}"] if problem else []


def check_backlog(text: str, archived: list[str]) -> tuple[list[str], set[str]]:
    """Check the whole backlog.

    Args:
        text: The BACKLOG.md text.
        archived: Names of the folders under ``openspec/changes/archive``.

    Returns:
        The problems found, and the IDs of the open items.
    """
    items, problems = parse(text)
    ids = [item.id for item in items]
    problems += [f"duplicate ID {name}" for name in sorted({i for i in ids if ids.count(i) > 1})]
    for item in items:
        problems += check_item(item, archived)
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


# --- Tests of the checker itself, on small samples --------------------------


def _entry(
    item_id: str = "B-01",
    section: str = "Open",
    **overrides: str | None,
) -> str:
    """One well-formed item block; a field set to ``None`` is left out."""
    if section == "Open":
        fields = {
            "kind": "spec",
            "trigger": "before the next due change",
            "origin": "a review",
            "why": "it matters",
            "added": "2026-11-24",
        }
    else:
        fields = {"kind": "spec", "closed": "dropped: not needed", "date": "2026-11-25"}
    fields.update({k: v for k, v in overrides.items() if v is not None})
    for key, value in overrides.items():
        if value is None:
            fields.pop(key, None)
    lines = [f"### {item_id} Some title", *(f"- {key}: {value}" for key, value in fields.items())]
    return "\n".join(lines) + "\n"


def _backlog(open_items: str = "", done_items: str = "") -> str:
    return f"# Backlog\n\nIntro text.\n\n## Open\n\n{open_items}\n## Done\n\n{done_items}"


def test_a_well_formed_backlog_has_no_problems() -> None:
    text = _backlog(_entry("B-01"), _entry("B-02", "Done"))
    problems, open_ids = check_backlog(text, [])
    assert problems == []
    assert open_ids == {"B-01"}


def test_an_empty_backlog_is_fine_but_both_sections_are_required() -> None:
    assert check_backlog(_backlog(), [])[0] == []
    problems, _ = check_backlog("# Backlog\n\n## Open\n", [])
    assert problems == ["missing section '## Done'"]


def test_unknown_section_and_item_outside_sections_are_reported() -> None:
    text = "### B-01 Early\n- kind: spec\n\n## Later\n\n## Open\n\n## Done\n"
    problems, _ = check_backlog(text, [])
    assert any("outside Open and Done" in p for p in problems)
    assert any("unknown section '## Later'" in p for p in problems)


def test_duplicate_ids_are_reported_across_sections() -> None:
    text = _backlog(_entry("B-01"), _entry("B-01", "Done"))
    assert "duplicate ID B-01" in check_backlog(text, [])[0]


def test_a_missing_field_names_the_item_and_the_field() -> None:
    problems, _ = check_backlog(_backlog(_entry("B-02", trigger=None)), [])
    assert any("B-02" in p and "missing 'trigger'" in p for p in problems)


def test_a_typo_in_a_field_name_is_reported() -> None:
    text = _backlog(_entry("B-03").replace("- why:", "- whyy:"))
    problems, _ = check_backlog(text, [])
    assert any("unknown field 'whyy'" in p for p in problems)
    assert any("missing 'why'" in p for p in problems)


def test_bad_kind_and_bad_dates_are_reported() -> None:
    text = _backlog(_entry("B-04", kind="other", added="2026-13-01"))
    problems = check_backlog(text, [])[0]
    assert any("kind 'other'" in p for p in problems)
    assert any("'added' must be a date" in p for p in problems)


def test_a_bad_id_is_reported() -> None:
    problems, _ = check_backlog(_backlog(_entry("item-1")), [])
    assert any("ID must look like B-01" in p for p in problems)


def test_an_empty_or_someday_trigger_is_rejected() -> None:
    for trigger in ("", "someday", "Someday."):
        problems, _ = check_backlog(_backlog(_entry("B-05", trigger=trigger)), [])
        assert problems, f"trigger {trigger!r} should be rejected"


def test_a_done_item_must_name_an_archived_change_or_give_a_reason() -> None:
    archived = ["2026-11-24-add-backlog"]

    def done(closed: str) -> list[str]:
        return check_backlog(_backlog(done_items=_entry("B-06", "Done", closed=closed)), archived)[
            0
        ]

    assert done("change add-backlog") == []
    assert done("dropped: replaced by B-09") == []
    assert any("no archived change named 'nope'" in p for p in done("change nope"))
    assert any("needs a reason" in p for p in done("dropped:"))
    assert any("must be 'change <name>'" in p for p in done("finished"))


def test_todos_must_name_an_open_item() -> None:
    files = {
        "a.py": "# TODO(B-01): fine\n",
        "b.py": "x = 1  # TODO fix later\n",
        "c.py": "# FIXME(B-02) closed\n# XXX(B-99) unknown\n",
    }
    problems = todo_problems(files, {"B-01"})
    assert len(problems) == 3
    assert "b.py:1: TODO has no ID" in problems[0]
    assert any("B-02" in p for p in problems)
    assert any("B-99" in p for p in problems)


# --- The real repository ----------------------------------------------------


def _source_files() -> dict[str, str]:
    files = {}
    for folder in ("src", "tests", "scripts"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            if path.resolve() != THIS_FILE and "__pycache__" not in path.parts:
                files[path.relative_to(ROOT).as_posix()] = path.read_text(encoding="utf-8")
    return files


def test_the_real_backlog_is_well_formed_and_every_todo_points_at_it() -> None:
    assert BACKLOG.is_file(), "BACKLOG.md is missing from the repository root"
    archived = [p.name for p in ARCHIVE.iterdir() if p.is_dir()] if ARCHIVE.is_dir() else []
    problems, open_ids = check_backlog(BACKLOG.read_text(encoding="utf-8"), archived)
    problems += todo_problems(_source_files(), open_ids)
    assert problems == []
