"""Checks that BACKLOG.md is well formed and that code TODOs point at open backlog items.

The backlog is the one list of deferred work. It only stays useful if every open
item says when to act (a trigger), IDs are never reused, finished items point at
the change that finished them, and no stray TODO lives only in a source file.
"""

import re
import subprocess
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import pytest

from support.commit_hashes import CommitExists, commits_problem, git_commit_exists

ROOT = Path(__file__).resolve().parents[2]
BACKLOG = ROOT / "BACKLOG.md"
ARCHIVE = ROOT / "openspec" / "changes" / "archive"
THIS_FILE = Path(__file__).resolve()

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
            "estimate": "medium, $12-22, 25-50 min",
        }
    else:
        fields = {"kind": "spec", "closed": f"dropped: {NO_WORK_TEXT}", "date": "2026-11-25"}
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


def _estimate_problems(section: str, estimate: str | None) -> list[str]:
    entry = _entry("B-02", section, estimate=estimate)
    text = _backlog(entry) if section == "Open" else _backlog(done_items=entry)
    return check_backlog(text, [])[0]


@pytest.mark.parametrize(
    "estimate",
    [
        "medium, $12-22, 25-50 min",
        "small, $1-1, 5-5 min",
        "large, $100-300, 120-480 min",
        "small, $2-4, 10-20 min; little to count, widened by half",
    ],
)
def test_a_well_formed_estimate_is_accepted(estimate: str) -> None:
    assert _estimate_problems("Open", estimate) == []


@pytest.mark.parametrize(
    "estimate",
    [
        "huge, $12-22, 25-50 min",  # unknown size
        "medium, 12-22, 25-50 min",  # missing $
        "medium, $22-12, 25-50 min",  # cost low above high
        "medium, $12-22, 50-25 min",  # time low above high
        "medium, $12-22, 25-50",  # missing min
        "medium, $12-22, 25-50 min; ",  # empty note
    ],
)
def test_a_malformed_estimate_is_one_problem(estimate: str) -> None:
    found = _estimate_problems("Open", estimate)
    assert len(found) == 1
    assert found[0].endswith(": estimate must look like 'medium, $12-22, 25-50 min'")
    assert found[0].startswith("B-02 (line ")


def test_an_open_item_needs_an_estimate() -> None:
    found = _estimate_problems("Open", None)
    assert len(found) == 1
    assert found[0].endswith(": missing 'estimate'")


def test_a_done_item_may_lack_an_estimate_or_keep_one() -> None:
    assert _estimate_problems("Done", None) == []
    assert _estimate_problems("Done", "small, $1-2, 5-10 min") == []
    assert len(_estimate_problems("Done", "small, 1-2, 5-10 min")) == 1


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


FULL_A = "0123456789abcdef0123456789abcdef01234567"
FULL_B = "89abcdef0123456789abcdef0123456789abcdef"
FULL_UNKNOWN = "fedcba9876543210fedcba9876543210fedcba98"
KNOWN_COMMITS = {FULL_A, FULL_B}


def _commit_problems(
    commits: str | None,
    section: str = "Done",
    every_hash_exists: bool = False,
    closed: str = "change add-backlog",
    exempt: frozenset[str] = frozenset(),
) -> list[str]:
    """Check one item (B-07) with a ``commits`` value.

    The item is closed by an archived change unless ``closed`` says otherwise. Only two
    hashes name a commit, unless ``every_hash_exists``: then only the format rule can reject a
    value. ``exempt`` is the set of IDs allowed to have no ``commits`` line.
    """
    overrides = {"closed": closed} if section == "Done" else {}
    entry = _entry("B-07", section, commits=commits, **overrides)
    text = _backlog(entry) if section == "Open" else _backlog(done_items=entry)
    exists: CommitExists = (lambda _name: True) if every_hash_exists else KNOWN_COMMITS.__contains__
    return check_backlog(text, ["2026-11-25-add-backlog"], exists, exempt)[0]


def test_a_done_item_names_its_commits_as_full_hashes() -> None:
    assert _commit_problems(FULL_A) == []
    assert _commit_problems(f"{FULL_A}, {FULL_B}") == []


def test_a_done_item_closed_by_a_change_needs_commits() -> None:
    found = _commit_problems(None)
    assert any("B-07" in p and "needs 'commits'" in p for p in found), found


def test_an_exempt_done_item_may_have_no_commits_but_may_have_them() -> None:
    assert _commit_problems(None, exempt=frozenset({"B-07"})) == []
    assert _commit_problems(FULL_A, exempt=frozenset({"B-07"})) == []


def test_an_exemption_covers_only_the_item_it_names() -> None:
    found = _commit_problems(None, exempt=frozenset({"B-08"}))
    assert any("B-07" in p and "needs 'commits'" in p for p in found), found


def test_a_dropped_done_item_needs_commits_unless_it_took_no_work_here() -> None:
    found = _commit_problems(None, closed="dropped: done directly")
    assert any(
        "B-07" in p and "needs 'commits'" in p and "no work in this repository" in p for p in found
    ), found
    assert _commit_problems(None, closed="dropped: no work in this repository, see B-09") == []
    assert _commit_problems(FULL_A, closed="dropped: done directly") == []
    found = _commit_problems("abc1234", closed="dropped: done directly", every_hash_exists=True)
    assert any("must be 40 lowercase hex" in p for p in found), found


def test_a_done_item_refuses_a_commits_value_that_is_not_a_list_of_full_hashes() -> None:
    too_long = "0" * 41
    for bad in ("", "abc1234", "abc123", FULL_A[:39], FULL_A[:12], "ABC" + FULL_A[3:],
                FULL_A[:-1] + "g", f"{FULL_A},{FULL_B}", f"{FULL_A}; {FULL_B}", f"{FULL_A}, ",
                too_long, "HEAD"):  # fmt: skip
        found = _commit_problems(bad, every_hash_exists=True)
        assert any(
            "B-07" in p and "commits" in p and "must be 40 lowercase hex" in p for p in found
        ), f"{bad!r}: {found}"


def test_a_done_item_refuses_a_hash_that_names_no_commit() -> None:
    found = _commit_problems(f"{FULL_A}, {FULL_UNKNOWN}")
    assert any(f"'{FULL_UNKNOWN}' names no commit" in p for p in found), found


def test_commits_on_an_open_item_is_refused() -> None:
    found = _commit_problems(FULL_A, section="Open")
    assert any("B-07" in p and "'commits' belongs on a Done item" in p for p in found), found


def test_the_commit_check_accepts_the_last_commit_and_refuses_an_unknown_one() -> None:
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    assert len(head) == 40
    assert git_commit_exists(head)
    assert git_commit_exists(head[:7])
    assert not git_commit_exists("0" * 40)
    assert commits_problem(head) is None
    assert "must be 40 lowercase hex" in (commits_problem(head[:12]) or "")
    assert commits_problem("0" * 40) == f"'{'0' * 40}' names no commit"


def test_a_hash_must_name_a_commit_not_another_kind_of_object() -> None:
    tree = subprocess.run(
        ["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    assert not git_commit_exists(tree)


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
