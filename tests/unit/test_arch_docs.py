"""Checks the architecture documentation: the decision log, drivers and health log.

The ADR log only helps if it stays true: every record has the same fields, a
superseded decision points at its replacement, the index lists exactly the
files, and nothing refers to a decision that does not exist. This file holds
the checker (like ``test_backlog.py``), tests of the checker on small samples,
and one test of the real repository.
"""

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from support.commit_hashes import CommitExists, commits_problem, git_commit_exists

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "architecture"
DECISIONS = DOCS / "decisions"
CHANGES = ROOT / "openspec" / "changes"
THIS_FILE = Path(__file__).resolve()

STATUSES = {"proposed", "accepted", "superseded", "rejected"}
REQUIRED_FIELDS = ("status", "date", "origin")
KNOWN_FIELDS = {*REQUIRED_FIELDS, "supersedes", "superseded-by"}
REQUIRED_SECTIONS = ("Context", "Decision", "Options considered", "Consequences")
NO_ALTERNATIVES = "No alternatives were recorded."
DRIVER_SECTIONS = ("Quality attributes", "Quality scenarios", "Constraints", "Out of scope")
QS_FIELDS = (
    "attribute", "source", "stimulus", "artifact", "environment",
    "response", "measure", "rating", "origin",
)  # fmt: skip
QS_HEADING = re.compile(r"^### QS-(?P<num>\d{2}) (?P<title>.+)$")
QS_RATING = re.compile(r"^[HML]/[HML]$")
RISK_FIELDS = (
    "status", "likelihood", "impact", "since", "statement",
    "mitigation", "owner", "review", "links",
)  # fmt: skip
RISK_STATUSES = ("open", "mitigating", "accepted", "closed", "realized")
RISK_LEVELS = ("low", "medium", "high")
RISK_HEADING = re.compile(r"^## RK-(?P<num>\d{2}) (?P<title>.+)$")
RISK_SINCE = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2}), .+$")
RISK_MITIGATION = re.compile(r"^(avoid|reduce|transfer|accept): .+$")
NO_COMMIT_TEXT = "without a commit"
"""What a mitigation says when its entry was closed by an audit or a retro, with no work."""
INITIAL_ORIGIN = "initial exploration"

HEALTH_FORMAT = "'## H-nn YYYY-MM-DD | scope: full | commit: <sha>'"
HEADING = re.compile(r"^# ADR-(?P<num>\d{2}) (?P<title>.+)$")
FIELD = re.compile(r"^- (?P<key>[a-z-]+): ?(?P<value>.*)$")
SECTION = re.compile(r"^## (?P<name>.+)$")
FILE_NAME = re.compile(r"^(?P<num>\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
INDEX_ROW = re.compile(
    r"^\| \[ADR-(?P<num>\d{2})\]\((?P<path>[^)]+)\) \| (?P<title>.+?)"
    r" \| (?P<status>\w+) \| (?P<date>[\d-]+) \|$"
)
REFERENCE = re.compile(r"\bADR-(\d{2})\b")
HEALTH_HEADING = re.compile(
    r"^## H-(?P<num>\d{2,}) (?P<date>\d{4}-\d{2}-\d{2}) \| scope: (?P<scope>full|review)"
    r" \| commit: (?P<commit>[0-9a-f]{7,40}|working-tree)$"
)


@dataclass
class Adr:
    """One decision record: its file name, number, title, fields and sections."""

    file: str
    num: str = ""
    title: str = ""
    fields: dict[str, str] = field(default_factory=dict)
    sections: dict[str, str] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)


def parse_adr(file: str, text: str) -> Adr:
    """Read one ADR file into its heading, fields and sections.

    Args:
        file: The file name, used in problem messages and to check the number.
        text: The whole file text.

    Returns:
        The record, with ``problems`` listing what could not be read.
    """
    adr = Adr(file)
    lines = text.splitlines()
    match = HEADING.match(lines[0]) if lines else None
    if match is None:
        adr.problems.append(f"{file}: the first line must be '# ADR-NN Title'")
    else:
        adr.num, adr.title = match["num"], match["title"]
    current: str | None = None
    for line in lines[1:]:
        section = SECTION.match(line)
        if section:
            current = section["name"]
            adr.sections[current] = ""
        elif current is not None:
            adr.sections[current] += line + "\n"
        elif FIELD.match(line):
            found = FIELD.match(line)
            assert found is not None
            adr.fields[found["key"]] = found["value"].strip()
    return adr


def _iso_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _origin_problem(value: str, changes: set[str]) -> str | None:
    """Say what is wrong with an ``origin`` value, or ``None`` if it is fine."""
    for name in (part.strip() for part in value.split(",")):
        if name == INITIAL_ORIGIN:
            continue
        if not any(known == name or known.endswith("-" + name) for known in changes):
            return f"origin '{name}' is neither '{INITIAL_ORIGIN}' nor a change name"
    return None


def _field_problems(adr: Adr, changes: set[str]) -> list[str]:
    """List the problems with a record's fields: required, known, valid values."""
    where = adr.file
    problems = [f"{where}: missing '{key}'" for key in REQUIRED_FIELDS if not adr.fields.get(key)]
    problems += [f"{where}: unknown field '{key}'" for key in adr.fields if key not in KNOWN_FIELDS]
    status = adr.fields.get("status")
    if status and status not in STATUSES:
        problems.append(f"{where}: status '{status}' is not one of {sorted(STATUSES)}")
    if adr.fields.get("date") and not _iso_date(adr.fields["date"]):
        problems.append(f"{where}: 'date' must be a date like 2026-11-26")
    origin = adr.fields.get("origin")
    if origin and (problem := _origin_problem(origin, changes)):
        problems.append(f"{where}: {problem}")
    return problems


def check_adr(adr: Adr, changes: set[str]) -> list[str]:
    """List the problems with one record's file name, fields and sections."""
    where = adr.file
    problems = list(adr.problems)
    name = FILE_NAME.match(adr.file)
    if name is None:
        problems.append(f"{where}: file name must look like 01-short-slug.md")
    elif adr.num and name["num"] != adr.num:
        problems.append(f"{where}: file number {name['num']} does not match heading ADR-{adr.num}")
    problems += _field_problems(adr, changes)
    problems += [
        f"{where}: missing section '## {s}'" for s in REQUIRED_SECTIONS if s not in adr.sections
    ]
    options = adr.sections.get("Options considered", "")
    if (
        "Options considered" in adr.sections
        and "|" not in options
        and NO_ALTERNATIVES not in options
    ):
        problems.append(f"{where}: options need a table or the line '{NO_ALTERNATIVES}'")
    return problems


def check_supersession(adrs: list[Adr]) -> list[str]:
    """Check that supersession links resolve, agree both ways, and match the status."""
    by_id = {f"ADR-{a.num}": a for a in adrs}
    problems = []
    for adr in adrs:
        me = f"ADR-{adr.num}"
        for key, back in (("supersedes", "superseded-by"), ("superseded-by", "supersedes")):
            target = adr.fields.get(key)
            if not target:
                continue
            other = by_id.get(target)
            if other is None:
                problems.append(f"{adr.file}: {key} {target} does not exist")
            elif other.fields.get(back) != me:
                problems.append(
                    f"{adr.file}: {key} {target}, but {target} does not say '{back}: {me}'"
                )
        if adr.fields.get("status") == "superseded" and not adr.fields.get("superseded-by"):
            problems.append(f"{adr.file}: a superseded decision must name 'superseded-by'")
        if adr.fields.get("superseded-by") and adr.fields.get("status") != "superseded":
            problems.append(f"{adr.file}: has 'superseded-by' but its status is not 'superseded'")
    return problems


def check_ids(adrs: list[Adr]) -> list[str]:
    """Report decision numbers used by more than one file."""
    nums = [a.num for a in adrs if a.num]
    return [f"duplicate ADR-{n}" for n in sorted({n for n in nums if nums.count(n) > 1})]


def check_index(text: str, adrs: list[Adr]) -> list[str]:
    """Check that the index table in the README lists exactly the decision files."""
    rows = {m["num"]: m for line in text.splitlines() if (m := INDEX_ROW.match(line))}
    problems = []
    for adr in adrs:
        row = rows.get(adr.num)
        if row is None:
            problems.append(f"the index has no row for ADR-{adr.num}")
            continue
        expected = {
            "path": f"decisions/{adr.file}",
            "title": adr.title,
            "status": adr.fields.get("status", ""),
            "date": adr.fields.get("date", ""),
        }
        problems += [
            f"the index row for ADR-{adr.num} has {key} '{row[key]}', the file has '{value}'"
            for key, value in expected.items()
            if row[key] != value
        ]
    known = {a.num for a in adrs}
    return problems + [
        f"the index lists ADR-{n}, which has no file" for n in sorted(set(rows) - known)
    ]


def check_drivers(text: str) -> list[str]:
    """Check that the drivers file has its sections, each with some content."""
    problems = []
    for name in DRIVER_SECTIONS:
        match = re.search(rf"^## {re.escape(name)}\n(?P<body>.*?)(?=^## |\Z)", text, re.M | re.S)
        if match is None:
            problems.append(f"drivers.md: missing section '## {name}'")
        elif not match["body"].strip():
            problems.append(f"drivers.md: section '## {name}' is empty")
    return problems


def check_references(files: dict[str, str], known: set[str]) -> list[str]:
    """List ``ADR-nn`` mentions that name no existing decision."""
    return [
        f"{name}:{number}: ADR-{num} does not exist"
        for name, text in files.items()
        for number, line in enumerate(text.splitlines(), 1)
        for num in REFERENCE.findall(line)
        if num not in known
    ]


def check_health_log(text: str) -> list[str]:
    """Check the health-log headings: format, valid dates, unique numbers."""
    problems = []
    nums = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("## "):
            continue
        match = HEALTH_HEADING.match(line)
        if match is None:
            problems.append(f"health-log.md:{number}: heading must be {HEALTH_FORMAT}")
            continue
        nums.append(match["num"])
        if not _iso_date(match["date"]):
            problems.append(f"health-log.md:{number}: '{match['date']}' is not a date")
    return problems + [
        f"health-log.md: duplicate H-{n}" for n in sorted({n for n in nums if nums.count(n) > 1})
    ]


def check_marker(text: str, archived: set[str]) -> list[str]:
    """Check that every name in the audit marker is an archived change."""
    return [f".audited: '{n}' is not an archived change" for n in text.split() if n not in archived]


def _entries(body: str, marker: str) -> list[tuple[str, list[str]]]:
    """Split a body at the lines that start with ``marker``; return (heading, field lines).

    Any such line opens an entry, so the caller can report a malformed heading.
    """
    entries: list[tuple[str, list[str]]] = []
    for line in body.splitlines():
        if line.startswith(marker):
            entries.append((line, []))
        elif entries and FIELD.match(line):
            entries[-1][1].append(line)
    return entries


def _field_pairs(lines: list[str]) -> list[tuple[str, str]]:
    pairs = []
    for line in lines:
        found = FIELD.match(line)
        assert found is not None
        pairs.append((found["key"], found["value"].strip()))
    return pairs


def check_quality_scenarios(text: str) -> list[str]:
    """Check the drivers file's quality scenarios: headings, numbering, fields, rating."""
    match = re.search(r"^## Quality scenarios\n(?P<body>.*?)(?=^## |\Z)", text, re.M | re.S)
    if match is None:
        return ["drivers.md: missing section '## Quality scenarios'"]
    entries = _entries(match["body"], "### ")
    problems = [] if entries else ["drivers.md: no quality scenario under '## Quality scenarios'"]
    for index, (line, lines) in enumerate(entries, 1):
        head = QS_HEADING.match(line)
        if head is None:
            problems.append(f"drivers.md: heading must be '### QS-nn <title>': {line}")
            continue
        where = f"QS-{head['num']}"
        if int(head["num"]) != index:
            problems.append(f"{where}: numbers must run from 01 without gaps, expected {index:02d}")
        pairs = _field_pairs(lines)
        if tuple(key for key, _ in pairs) != QS_FIELDS:
            problems.append(f"{where}: fields must be {', '.join(QS_FIELDS)} in this order")
            continue
        problems += [f"{where}: field '{key}' is empty" for key, value in pairs if not value]
        rating = dict(pairs)["rating"]
        if rating and not QS_RATING.match(rating):
            problems.append(f"{where}: rating must look like H/M, got '{rating}'")
    return problems


def _risk_value_problems(where: str, values: dict[str, str], known: set[str]) -> list[str]:
    """List the problems with the values of one register entry's fields."""
    problems = [f"{where}: field '{key}' is empty" for key in RISK_FIELDS if not values[key]]
    if values["status"] and values["status"] not in RISK_STATUSES:
        problems.append(f"{where}: status must be one of {RISK_STATUSES}")
    for key in ("likelihood", "impact"):
        if values[key] and values[key] not in RISK_LEVELS:
            problems.append(f"{where}: {key} must be one of {RISK_LEVELS}")
    since = RISK_SINCE.match(values["since"])
    if values["since"] and (since is None or not _iso_date(since["date"])):
        problems.append(f"{where}: since must be 'YYYY-MM-DD, <origin>'")
    statement = values["statement"]
    if statement and not (statement.startswith("If ") and ", then " in statement):
        problems.append(f"{where}: statement must be 'If <condition>, then <consequence>'")
    if values["mitigation"] and not RISK_MITIGATION.match(values["mitigation"]):
        problems.append(f"{where}: mitigation must start with avoid, reduce, transfer or accept")
    links = [part.strip() for part in values["links"].split(",") if part.strip()]
    if links != ["none"]:
        problems += [f"{where}: link '{n}' resolves to nothing" for n in links if n not in known]
    return problems


def _commits_problems(where: str, values: dict[str, str], commit_exists: CommitExists) -> list[str]:
    """A closed entry adds ``commits`` after ``links`` (L-30); no other entry may.

    An entry closed without a commit of work says so in its mitigation and may leave it out.
    """
    closed = values["status"] == "closed"
    if "commits" not in values:
        if closed and NO_COMMIT_TEXT not in values["mitigation"]:
            return [
                f"{where}: a closed entry needs 'commits', "
                f"or '{NO_COMMIT_TEXT}' in its mitigation (L-30)"
            ]
        return []
    if not closed:
        return [f"{where}: 'commits' belongs on a closed entry, not on {values['status']!r}"]
    problem = commits_problem(values["commits"], commit_exists)
    return [f"{where}: commits {problem}"] if problem else []


def check_register(
    text: str, known_links: set[str], commit_exists: CommitExists = git_commit_exists
) -> list[str]:
    """Check the risk register: title line, entry headings, numbering, fields and values.

    ``known_links`` holds the ids a link may name (QS-nn, ADR-nn, B-nn, H-nn).
    ``commit_exists`` says whether a hash names a commit; sample tests replace it.
    """
    lines = text.splitlines()
    problems = []
    if not lines or lines[0] != "# Risk register":
        problems.append("risks.md: first line must be '# Risk register'")
    for index, (line, field_lines) in enumerate(_entries(text, "## "), 1):
        head = RISK_HEADING.match(line)
        if head is None:
            problems.append(f"risks.md: heading must be '## RK-nn <title>': {line}")
            continue
        where = f"RK-{head['num']}"
        if int(head["num"]) != index:
            problems.append(f"{where}: numbers must run from 01 without gaps, expected {index:02d}")
        pairs = _field_pairs(field_lines)
        keys = tuple(key for key, _ in pairs)
        if keys not in (RISK_FIELDS, (*RISK_FIELDS, "commits")):
            problems.append(f"{where}: fields must be {', '.join(RISK_FIELDS)} in this order")
            continue
        values = dict(pairs)
        problems += _risk_value_problems(where, values, known_links)
        problems += _commits_problems(where, values, commit_exists)
    return problems


# --- Tests of the checker itself, on small samples --------------------------

CHANGES_SAMPLE = {"2026-11-24-add-task-command", "2026-11-25-add-done-and-rm"}


def _adr_text(
    num: str = "01",
    *,
    drop: tuple[str, ...] = (),
    options: str = "| Option | Why not |\n|---|---|\n| A | slower |\n",
    **overrides: str,
) -> str:
    """One well-formed record; ``drop`` removes fields or sections by name."""
    fields = {"status": "accepted", "date": "2026-11-26", "origin": "add-task-command"}
    fields.update({k.replace("_", "-"): v for k, v in overrides.items()})
    head = [f"# ADR-{num} A decision"] + [f"- {k}: {v}" for k, v in fields.items() if k not in drop]
    sections = {
        "Context": "Why.\n",
        "Decision": "What.\n",
        "Options considered": options,
        "Consequences": "So.\n",
    }
    body = [f"\n## {name}\n\n{text}" for name, text in sections.items() if name not in drop]
    return "\n".join(head) + "\n" + "".join(body)


def _parse(num: str = "01", slug: str = "short-slug", **kwargs: Any) -> Adr:
    return parse_adr(f"{num}-{slug}.md", _adr_text(num, **kwargs))


def test_a_well_formed_record_has_no_problems() -> None:
    assert check_adr(_parse(), CHANGES_SAMPLE) == []


def test_the_first_line_must_be_the_heading() -> None:
    adr = parse_adr("01-x.md", "Not a heading\n- status: accepted\n")
    assert any("first line must be" in p for p in check_adr(adr, CHANGES_SAMPLE))


def test_file_name_and_heading_number_must_agree() -> None:
    adr = parse_adr("02-short-slug.md", _adr_text("01"))
    assert any("does not match heading ADR-01" in p for p in check_adr(adr, CHANGES_SAMPLE))
    bad = parse_adr("one-short.md", _adr_text("01"))
    assert any("file name must look like" in p for p in check_adr(bad, CHANGES_SAMPLE))


def test_missing_fields_sections_and_typos_are_reported() -> None:
    for name in ("status", "date", "origin"):
        adr = _parse(drop=(name,))
        assert any(f"missing '{name}'" in p for p in check_adr(adr, CHANGES_SAMPLE))
    for name in REQUIRED_SECTIONS:
        adr = _parse(drop=(name,))
        assert any(f"missing section '## {name}'" in p for p in check_adr(adr, CHANGES_SAMPLE))
    typo = parse_adr("01-short-slug.md", _adr_text().replace("- status:", "- statuss:"))
    problems = check_adr(typo, CHANGES_SAMPLE)
    assert any("unknown field 'statuss'" in p for p in problems)
    assert any("missing 'status'" in p for p in problems)


def test_bad_status_and_bad_date_are_reported() -> None:
    problems = check_adr(_parse(status="decided", date="2026-13-01"), CHANGES_SAMPLE)
    assert any("status 'decided'" in p for p in problems)
    assert any("'date' must be a date" in p for p in problems)


def test_origin_must_be_the_initial_exploration_or_known_changes() -> None:
    assert check_adr(_parse(origin="initial exploration"), CHANGES_SAMPLE) == []
    assert check_adr(_parse(origin="add-task-command, add-done-and-rm"), CHANGES_SAMPLE) == []
    problems = check_adr(_parse(origin="add-task-command, no-such-change"), CHANGES_SAMPLE)
    assert any("'no-such-change'" in p for p in problems)


def test_options_need_a_table_or_the_no_alternatives_line() -> None:
    assert check_adr(_parse(options=NO_ALTERNATIVES + "\n"), CHANGES_SAMPLE) == []
    problems = check_adr(_parse(options="We thought about it.\n"), CHANGES_SAMPLE)
    assert any("options need a table" in p for p in problems)


def test_duplicate_numbers_are_reported() -> None:
    adrs = [_parse("01", "a"), _parse("01", "b")]
    assert check_ids(adrs) == ["duplicate ADR-01"]
    assert check_ids([_parse("01", "a"), _parse("02", "b")]) == []


def test_supersession_must_agree_both_ways_and_match_the_status() -> None:
    old = _parse("01", "old", status="superseded", superseded_by="ADR-02")
    new = _parse("02", "new", supersedes="ADR-01")
    assert check_supersession([old, new]) == []
    lonely = _parse("02", "new", supersedes="ADR-01")
    problems = check_supersession([_parse("01", "old"), lonely])
    assert any("does not say 'superseded-by: ADR-02'" in p for p in problems)
    assert any(
        "must name 'superseded-by'" in p
        for p in check_supersession([_parse("01", status="superseded")])
    )
    wrong_status = _parse("01", "old", superseded_by="ADR-02")
    problems = check_supersession([wrong_status, new])
    assert any("status is not 'superseded'" in p for p in problems)
    assert any(
        "ADR-09 does not exist" in p
        for p in check_supersession([_parse("01", supersedes="ADR-09")])
    )


def test_the_index_must_equal_the_files() -> None:
    adrs = [_parse("01", "a"), _parse("02", "b", status="proposed")]
    rows = [
        "| ID | Title | Status | Date |",
        "|---|---|---|---|",
        "| [ADR-01](decisions/01-a.md) | A decision | accepted | 2026-11-26 |",
        "| [ADR-02](decisions/02-b.md) | A decision | proposed | 2026-11-26 |",
    ]
    assert check_index("\n".join(rows), adrs) == []
    problems = check_index("\n".join(rows[:3]), adrs)
    assert problems == ["the index has no row for ADR-02"]
    stale = "\n".join(rows).replace("| proposed |", "| accepted |")
    assert any("status 'accepted', the file has 'proposed'" in p for p in check_index(stale, adrs))
    extra = "\n".join([*rows, "| [ADR-07](decisions/07-x.md) | X | accepted | 2026-11-26 |"])
    assert any("ADR-07, which has no file" in p for p in check_index(extra, adrs))
    wrong_path = "\n".join(rows).replace("decisions/01-a.md", "decisions/01-z.md")
    assert any("path 'decisions/01-z.md'" in p for p in check_index(wrong_path, adrs))


def test_the_drivers_file_needs_each_section_with_content() -> None:
    good = "".join(f"## {name}\n\n- something\n\n" for name in DRIVER_SECTIONS)
    assert check_drivers(good) == []
    assert check_drivers(good.replace("## Constraints", "## Limits")) == [
        "drivers.md: missing section '## Constraints'"
    ]
    empty = good.replace("- something\n\n## Quality scenarios", "\n## Quality scenarios")
    assert "drivers.md: section '## Quality attributes' is empty" in check_drivers(empty)


def test_references_to_missing_decisions_are_reported() -> None:
    files = {"a.md": "see ADR-01 and ADR-02\nnext ADR-nn ADR-1\n", "b.py": "# ADR-03\n"}
    problems = check_references(files, {"01"})
    assert problems == ["a.md:1: ADR-02 does not exist", "b.py:1: ADR-03 does not exist"]


def test_health_log_headings_are_checked() -> None:
    ok = "# Health log\n\n## H-01 2026-11-26 | scope: full | commit: abc1234\n\nnotes\n"
    assert check_health_log(ok) == []
    assert check_health_log("# Health log\n") == []
    assert any("heading must be" in p for p in check_health_log("## Audit one\n"))
    bad_date = "## H-01 2026-13-40 | scope: full | commit: abc1234\n"
    assert any("not a date" in p for p in check_health_log(bad_date))
    twice = ok + "\n## H-01 2026-11-27 | scope: review | commit: working-tree\n"
    assert check_health_log(twice) == ["health-log.md: duplicate H-01"]


def test_the_marker_may_only_name_archived_changes() -> None:
    assert check_marker("a\nb\n", {"a", "b", "c"}) == []
    assert check_marker("a\nz\n", {"a"}) == [".audited: 'z' is not an archived change"]


def _qs_entry(num: int) -> str:
    fields = dict.fromkeys(QS_FIELDS, "something")
    fields["rating"] = "H/M"
    return f"### QS-{num:02d} A scenario\n" + "".join(f"- {k}: {v}\n" for k, v in fields.items())


GOOD_QS = "## Quality attributes\n\n- x\n\n## Quality scenarios\n\nIntro.\n\n" + "\n".join(
    _qs_entry(n) for n in (1, 2)
) + "\n## Constraints\n\n- y\n"  # fmt: skip


def test_well_formed_quality_scenarios_have_no_problems() -> None:
    assert check_quality_scenarios(GOOD_QS) == []


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (("## Quality scenarios", "## Scenarios"), "missing section '## Quality scenarios'"),
        (("### QS-01 A scenario", "### QS-1 A scenario"), "heading must be '### QS-nn"),
        (("### QS-01 A scenario", "### QS-01"), "heading must be '### QS-nn"),
        (("### QS-02 A scenario", "### QS-03 A scenario"), "QS-03: numbers must run from 01"),
        (("### QS-01 A scenario", "### QS-02 A scenario"), "QS-02: numbers must run from 01"),
        (("- source: something\n", ""), "QS-01: fields must be attribute, source"),
        (
            ("- attribute: something\n- source: s", "- source: s\n- attribute: something"),
            "QS-01: fields must be",
        ),
        (("- measure: something\n", "- measure:\n"), "QS-01: field 'measure' is empty"),
        (("- rating: H/M", "- rating: high"), "QS-01: rating must look like H/M"),
        (("- rating: H/M", "- rating: H/X"), "QS-01: rating must look like H/M"),
        (("- rating: H/M", "- rating: H/M/L"), "QS-01: rating must look like H/M"),
        (
            ("- origin: something\n", "- origin: something\n- extra: x\n"),
            "QS-01: fields must be",
        ),
    ],
)  # fmt: skip
def test_each_quality_scenario_rule_has_a_sample_that_breaks_it(
    change: tuple[str, str], expected: str
) -> None:
    assert change[0] in GOOD_QS
    problems = check_quality_scenarios(GOOD_QS.replace(*change, 1))
    assert any(expected in p for p in problems), problems


def test_a_section_without_scenarios_is_reported() -> None:
    text = "## Quality scenarios\n\nIntro only.\n\n## Constraints\n\n- y\n"
    assert any("no quality scenario" in p for p in check_quality_scenarios(text))


RISK_LINKS = {"QS-01", "ADR-21", "B-29", "H-02"}


def _risk_entry(num: int = 1) -> str:
    return (
        f"## RK-{num:02d} A risk\n"
        "- status: open\n"
        "- likelihood: medium\n"
        "- impact: high\n"
        "- since: 2026-11-27, add-architecture-method-skills\n"
        "- statement: If a thing happens, then another thing breaks for the user.\n"
        "- mitigation: reduce: add a test\n"
        "- owner: Lead\n"
        "- review: when the thing changes\n"
        "- links: QS-01, ADR-21\n"
    )


RISK_INTRO = "# Risk register\n\nIntro text.\nNewest last.\n\n"
GOOD_REGISTER = RISK_INTRO + _risk_entry(1) + "\n" + _risk_entry(2)


def test_an_empty_register_and_a_well_formed_one_have_no_problems() -> None:
    assert check_register(RISK_INTRO, RISK_LINKS) == []
    assert check_register(GOOD_REGISTER, RISK_LINKS) == []
    none_link = GOOD_REGISTER.replace("- links: QS-01, ADR-21", "- links: none")
    assert check_register(none_link, RISK_LINKS) == []
    assert check_register(GOOD_REGISTER.replace("QS-01, ADR-21", "B-29,H-02"), RISK_LINKS) == []


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (("# Risk register", "# Risks"), "first line must be '# Risk register'"),
        (("## RK-01 A risk", "## RK-1 A risk"), "heading must be '## RK-nn"),
        (("## RK-01 A risk", "## Risk one"), "heading must be '## RK-nn"),
        (("## RK-02 A risk", "## RK-03 A risk"), "RK-03: numbers must run from 01"),
        (("## RK-01 A risk", "## RK-02 A risk"), "RK-02: numbers must run from 01"),
        (("- owner: Lead\n", ""), "RK-01: fields must be status, likelihood"),
        (("- status: open\n- likelihood: m", "- likelihood: m\n- status: open\n"), "RK-01: fields"),
        (("- owner: Lead\n", "- owner:\n"), "RK-01: field 'owner' is empty"),
        (("- status: open", "- status: pending"), "RK-01: status must be one of"),
        (("- likelihood: medium", "- likelihood: H"), "RK-01: likelihood must be one of"),
        (("- impact: high", "- impact: severe"), "RK-01: impact must be one of"),
        (("- since: 2026-11-27, add", "- since: 2026-13-27, add"), "RK-01: since must be"),
        (("- since: 2026-11-27, add", "- since: 2026-11-27 add"), "RK-01: since must be"),
        (("- since: 2026-11-27, add", "- since: soon, add"), "RK-01: since must be"),
        (("If a thing happens, then", "A thing happens, then"), "RK-01: statement must be"),
        (("If a thing happens, then", "If a thing happens so"), "RK-01: statement must be"),
        (("- mitigation: reduce: add", "- mitigation: hope: add"), "RK-01: mitigation must start"),
        (("- mitigation: reduce: add", "- mitigation: reduce add"), "RK-01: mitigation must start"),
        (("- links: QS-01, ADR-21", "- links: QS-09, ADR-21"), "RK-01: link 'QS-09' resolves"),
        (("- links: QS-01, ADR-21", "- links: ADR-99"), "RK-01: link 'ADR-99' resolves"),
        (("- links: QS-01, ADR-21", "- links: B-99"), "RK-01: link 'B-99' resolves"),
        (("- links: QS-01, ADR-21", "- links: H-09"), "RK-01: link 'H-09' resolves"),
    ],
)  # fmt: skip
def test_each_register_rule_has_a_sample_that_breaks_it(
    change: tuple[str, str], expected: str
) -> None:
    assert change[0] in GOOD_REGISTER
    problems = check_register(GOOD_REGISTER.replace(*change, 1), RISK_LINKS)
    assert any(expected in p for p in problems), problems


FULL_A = "0123456789abcdef0123456789abcdef01234567"
FULL_B = "89abcdef0123456789abcdef0123456789abcdef"
FULL_UNKNOWN = "fedcba9876543210fedcba9876543210fedcba98"
KNOWN_COMMITS = {FULL_A, FULL_B}
NO_COMMIT_MITIGATION = "accept: closed by the audit H-03, without a commit of work"


def _closed_entry(
    commits: str | None, status: str = "closed", mitigation: str | None = None
) -> str:
    """A register with one entry, after ``links`` adding a ``commits`` line unless ``None``."""
    entry = _risk_entry().replace("status: open", f"status: {status}")
    if mitigation is not None:
        entry = entry.replace("mitigation: reduce: add a test", f"mitigation: {mitigation}")
    if commits is not None:
        entry += f"- commits: {commits}\n"
    return RISK_INTRO + entry


def _commit_problems(text: str, every_hash_exists: bool = False) -> list[str]:
    """Check a register; only two hashes name a commit, unless ``every_hash_exists``."""
    exists: CommitExists = (lambda _name: True) if every_hash_exists else KNOWN_COMMITS.__contains__
    return check_register(text, RISK_LINKS, exists)


def test_a_closed_entry_names_its_commits_as_full_hashes() -> None:
    assert _commit_problems(_closed_entry(FULL_A)) == []
    assert _commit_problems(_closed_entry(f"{FULL_A}, {FULL_B}")) == []


def test_a_closed_entry_needs_commits() -> None:
    found = _commit_problems(_closed_entry(None))
    expected = (
        "RK-01: a closed entry needs 'commits', or 'without a commit' in its mitigation (L-30)"
    )
    assert expected in found, found


def test_a_closed_entry_closed_without_a_commit_of_work_needs_none_but_may_have_them() -> None:
    assert _commit_problems(_closed_entry(None, mitigation=NO_COMMIT_MITIGATION)) == []
    assert _commit_problems(_closed_entry(FULL_A, mitigation=NO_COMMIT_MITIGATION)) == []


def test_a_mitigation_that_only_resembles_the_exemption_does_not_exempt() -> None:
    for mitigation in ("reduce: add a commit of tests", "reduce: without tests, a commit later"):
        found = _commit_problems(_closed_entry(None, mitigation=mitigation))
        assert any("RK-01" in p and "needs 'commits'" in p for p in found), found


def test_an_entry_that_is_not_closed_needs_no_commits() -> None:
    for status in ("open", "mitigating", "accepted", "realized"):
        assert _commit_problems(_closed_entry(None, status)) == []


def test_commits_on_an_entry_that_is_not_closed_is_refused() -> None:
    for status in ("open", "mitigating", "accepted", "realized"):
        found = _commit_problems(_closed_entry(FULL_A, status))
        assert any("RK-01: 'commits' belongs on a closed entry" in p for p in found), found


def test_a_closed_entry_refuses_a_commits_value_that_is_not_a_list_of_full_hashes() -> None:
    for bad in ("", "abc1234", "abc123", "ABC" + FULL_A[3:], f"{FULL_A},{FULL_B}", f"{FULL_A}, ",
                "HEAD", FULL_A[:39], FULL_A[:12], "0" * 41):  # fmt: skip
        found = _commit_problems(_closed_entry(bad), every_hash_exists=True)
        assert any("RK-01: commits " in p and "must be 40 lowercase hex" in p for p in found), (
            f"{bad!r}: {found}"
        )


def test_a_closed_entry_refuses_a_hash_that_names_no_commit() -> None:
    found = _commit_problems(_closed_entry(f"{FULL_A}, {FULL_UNKNOWN}"))
    assert any(f"'{FULL_UNKNOWN}' names no commit" in p for p in found), found


def test_commits_must_come_after_links_and_be_the_only_extra_field() -> None:
    before = _closed_entry(None).replace("- links:", f"- commits: {FULL_A}\n- links:")
    assert any("RK-01: fields must be" in p for p in _commit_problems(before))
    twice = _closed_entry(FULL_A) + f"- commits: {FULL_A}\n"
    assert any("RK-01: fields must be" in p for p in _commit_problems(twice))


def test_every_valid_status_likelihood_and_impact_is_accepted() -> None:
    for status in RISK_STATUSES:
        text = _closed_entry(FULL_A if status == "closed" else None, status)
        assert _commit_problems(text, every_hash_exists=True) == []
    for level in RISK_LEVELS:
        text = RISK_INTRO + _risk_entry().replace("impact: high", f"impact: {level}")
        assert check_register(text, RISK_LINKS) == []
    for kind in ("avoid", "reduce", "transfer", "accept"):
        text = RISK_INTRO + _risk_entry().replace("reduce:", f"{kind}:")
        assert check_register(text, RISK_LINKS) == []


# --- The real repository ----------------------------------------------------


def _change_names() -> set[str]:
    archive = CHANGES / "archive"
    names = {p.name for p in archive.iterdir() if p.is_dir()} if archive.is_dir() else set()
    return names | {p.name for p in CHANGES.iterdir() if p.is_dir() and p.name != "archive"}


def _adrs() -> list[Adr]:
    return [
        parse_adr(p.name, p.read_text(encoding="utf-8")) for p in sorted(DECISIONS.glob("*.md"))
    ]


def _reference_files() -> dict[str, str]:
    """Every file that may mention a decision, except this test and the script test."""
    skip = {THIS_FILE.name, "test_architecture_candidates.py"}
    paths = [ROOT / "CLAUDE.md", ROOT / "openspec" / "config.yaml", ROOT / "README.md"]
    paths += sorted((ROOT / ".claude").rglob("*.md"))
    paths += sorted(DOCS.rglob("*.md"))
    paths += sorted((ROOT / "docs" / "team").rglob("*.md"))
    for folder in ("src", "tests", "scripts"):
        paths += [p for p in sorted((ROOT / folder).rglob("*.py")) if p.name not in skip]
    return {
        p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in paths if p.is_file()
    }


def test_the_decision_log_exists_and_every_record_is_well_formed() -> None:
    assert DECISIONS.is_dir(), "docs/architecture/decisions is missing"
    adrs = _adrs()
    assert adrs, "the decision log is empty"
    problems = check_ids(adrs) + check_supersession(adrs)
    for adr in adrs:
        problems += check_adr(adr, _change_names())
    assert problems == []


def test_the_index_drivers_and_health_log_are_in_order() -> None:
    problems = check_index((DOCS / "README.md").read_text(encoding="utf-8"), _adrs())
    problems += check_drivers((DOCS / "drivers.md").read_text(encoding="utf-8"))
    problems += check_health_log((DOCS / "health-log.md").read_text(encoding="utf-8"))
    marker = DOCS / ".audited"
    if marker.is_file():
        archive = CHANGES / "archive"
        problems += check_marker(
            marker.read_text(encoding="utf-8"), {p.name for p in archive.iterdir() if p.is_dir()}
        )
    assert problems == []


def test_every_mentioned_decision_exists() -> None:
    known = {a.num for a in _adrs()}
    assert check_references(_reference_files(), known) == []


def test_the_real_drivers_file_has_well_formed_quality_scenarios() -> None:
    text = (DOCS / "drivers.md").read_text(encoding="utf-8")
    assert check_quality_scenarios(text) == []
    assert len(re.findall(r"^### QS-\d{2} ", text, re.M)) >= 7


def _known_links() -> set[str]:
    """The ids a register link may name: scenarios, decisions, backlog items, health entries."""
    drivers = (DOCS / "drivers.md").read_text(encoding="utf-8")
    backlog = (ROOT / "BACKLOG.md").read_text(encoding="utf-8")
    health = (DOCS / "health-log.md").read_text(encoding="utf-8")
    return (
        {f"QS-{n}" for n in re.findall(r"^### QS-(\d{2}) ", drivers, re.M)}
        | {f"ADR-{a.num}" for a in _adrs()}
        | set(re.findall(r"^### (B-\d+) ", backlog, re.M))
        | {f"H-{n}" for n in re.findall(r"^## H-(\d{2,}) ", health, re.M)}
    )


def test_the_known_links_hold_an_id_from_each_of_the_four_sources() -> None:
    assert {"QS-01", "ADR-21", "B-01", "H-01"} <= _known_links()


def test_the_real_risk_register_exists_and_is_well_formed() -> None:
    register = DOCS / "risks.md"
    assert register.is_file(), "docs/architecture/risks.md is missing"
    assert check_register(register.read_text(encoding="utf-8"), _known_links()) == []
