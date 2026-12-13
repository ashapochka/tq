"""Checks how the acceptance report settles a security review's blocker findings.

``blocker_problems`` is defined here; the record-format checker is in
``tests/records/unit/test_security_reviews.py``. The real folder's focused records with a
blocker finding must be settled in the change's acceptance report, found through the map keys
``changes in progress`` and ``archived changes``.
"""

import re

import pytest

from guard_phase_report import starts_with
from support.samples import broken
from support.team_files import ROOT
from team_lib.repo_map import MAP_PATH, map_keys

BLOCKER_FINDING = re.compile(r"^### (F-\d+) .* \| blocker \|", re.MULTILINE)
OPENINGS = (
    "Security blocker fixed:",
    "Security blocker waived by the user:",
    "Open security blocker:",
)
AFTER_OPENING = re.compile(r"(?:\*\*)? (\S+) (F-\d+)")
WAIVED = "Security blocker waived by the user:"


def parse_acceptance_line(line: str) -> tuple[str, str, str] | None:
    """Return (opening, record file name, finding) of an acceptance line, or None."""
    for opening in OPENINGS:
        if starts_with(line, opening):
            match = AFTER_OPENING.match(line.split(opening, 1)[1])
            return (opening, match.group(1), match.group(2)) if match else None
    return None


GOOD = """# Security review: demo, 2026-12-11

- run: `demo security review`, security-architect, opus / medium
- mode: focused
- history scan: no leaks found

## Report

### F-01 secrets | blocker | confidence high
- where: a.py:1

### F-02 secrets | minor | confidence low
- where: b.py:2

## Decisions

F-01: accepted, fixed in demo
F-02: dismissed: a test value
"""


def blocker_problems(name: str, record: str, acceptance: str) -> list[str]:
    """Return what is wrong with how the acceptance report settles the record's blockers.

    Each blocker finding needs exactly one line in ``acceptance`` that starts (after a list
    mark and bold) with fixed, waived or open, then the record's file name and the finding; a
    waived line also needs the record's decision "F-nn: waived by the user".
    """
    problems = []
    lines = [line.strip() for line in acceptance.splitlines()]
    for finding in BLOCKER_FINDING.findall(record):
        found = []
        for line in lines:
            parsed = parse_acceptance_line(line)
            if parsed and parsed[1] == name and parsed[2] == finding:
                found.append(parsed[0])
        if len(found) != 1:
            problems.append(
                f"acceptance.md: {finding} of {name} needs exactly one security blocker line,"
                f" found {len(found)}"
            )
        elif found[0] == WAIVED and f"{finding}: waived by the user" not in record.splitlines():
            problems.append(f"acceptance.md: {finding} of {name} is waived, the record is not")
    return problems


NAME = "2026-12-11-demo.md"
FIXED_LINE = f"Security blocker fixed: {NAME} F-01 (abc1234)"
WAIVED_LINE = f"Security blocker waived by the user: {NAME} F-01"
WAIVED_RECORD = broken(GOOD, "F-01: accepted, fixed in demo", "F-01: waived by the user")


def test_a_blocker_settled_by_a_fixed_line_has_no_problems() -> None:
    assert blocker_problems(NAME, GOOD, f"report\n{FIXED_LINE}\n") == []


@pytest.mark.parametrize(
    "line",
    [
        pytest.param(f"- {FIXED_LINE}", id="list item"),
        pytest.param(f"**Security blocker fixed:** {NAME} F-01", id="bold"),
        pytest.param(f"Open security blocker: {NAME} F-01", id="open"),
        pytest.param(f"**- Open security blocker: {NAME} F-01**", id="bold list item"),
        pytest.param(f"1. Security blocker fixed: {NAME} F-01", id="numbered list item"),
    ],
)
def test_a_blocker_line_in_markdown_form_counts(line: str) -> None:
    # rules out: a start-of-line match that a list mark or bold marks defeat
    assert blocker_problems(NAME, GOOD, f"report\n{line}\n") == []


def test_a_waived_line_with_the_records_waiver_has_no_problems() -> None:
    assert blocker_problems(NAME, WAIVED_RECORD, f"{WAIVED_LINE}\n") == []


def test_a_record_without_a_blocker_needs_no_line() -> None:
    record = broken(GOOD, "| blocker |", "| minor |")
    assert blocker_problems(NAME, record, "report\n") == []


def test_a_missing_acceptance_line_fails() -> None:
    # rules out: a blocker finding with no line in the acceptance report passing
    assert blocker_problems(NAME, GOOD, "report\n") == [
        f"acceptance.md: F-01 of {NAME} needs exactly one security blocker line, found 0"
    ]


def test_two_acceptance_lines_for_one_blocker_fail() -> None:
    # rules out: a blocker both fixed and open passing
    text = f"{FIXED_LINE}\nOpen security blocker: {NAME} F-01\n"
    assert blocker_problems(NAME, GOOD, text) == [
        f"acceptance.md: F-01 of {NAME} needs exactly one security blocker line, found 2"
    ]


def test_a_line_naming_another_record_does_not_count() -> None:
    # rules out: a line for the same finding id of another record settling this one
    text = "Security blocker fixed: 2026-01-01-other.md F-01 (abc1234)\n"
    assert blocker_problems(NAME, GOOD, text) != []


def test_a_waived_line_without_the_records_waiver_fails() -> None:
    # rules out: a waiver the user never recorded in the review's decisions
    assert blocker_problems(NAME, GOOD, f"{WAIVED_LINE}\n") == [
        f"acceptance.md: F-01 of {NAME} is waived, the record is not"
    ]


@pytest.mark.parametrize(
    ("name", "change"),
    [
        pytest.param("2026-12-11-demo.md", "demo", id="plain"),
        pytest.param("2026-12-11-demo-r2.md", "demo", id="second record"),
        pytest.param("2026-12-11-demo-r12.md", "demo", id="twelfth record"),
        pytest.param(
            "2026-12-11-add-security-architect.md", "add-security-architect", id="dashed name"
        ),
    ],
)
def test_the_change_of_a_record_name(name: str, change: str) -> None:
    # rules out: a "-rN" suffix read as part of the change name
    assert change_of_record(name) == change


def test_a_blocker_without_an_acceptance_report_owes_nothing() -> None:
    # rules out: a live change before G2 failing for its missing report
    assert record_problems(NAME, GOOD, None) == []


def test_a_blocker_with_an_empty_acceptance_report_fails() -> None:
    # rules out: an existing but empty report passing as absent
    assert record_problems(NAME, GOOD, "") == [
        f"acceptance.md: F-01 of {NAME} needs exactly one security blocker line, found 0"
    ]


def change_of_record(name: str) -> str | None:
    """The change a record file belongs to; a same-day ``-rN`` record belongs to its change."""
    match = re.fullmatch(r"\d{4}-\d{2}-\d{2}-(.+?)(?:-r\d+)?\.md", name)
    return match.group(1) if match else None


def record_problems(name: str, record: str, acceptance: str | None) -> list[str]:
    """Like ``blocker_problems``, but a change with no acceptance report (None) owes nothing."""
    if acceptance is None:
        return []
    return blocker_problems(name, record, acceptance)


def acceptance_text(change: str) -> str | None:
    """The acceptance report of a change, from the live folder or the archive, or None."""
    keys = map_keys((ROOT / MAP_PATH).read_text(encoding="utf-8"))
    live = ROOT / keys["changes in progress"][0] / change / "acceptance.md"
    archived = sorted((ROOT / keys["archived changes"][0]).glob(f"*-{change}/acceptance.md"))
    for path in [live, *archived]:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    return None


def test_the_real_focused_records_settle_their_blockers() -> None:
    # passes by design: no real record has a blocker finding today
    keys = map_keys((ROOT / MAP_PATH).read_text(encoding="utf-8"))
    folder = ROOT / keys["security reviews"][0]
    assert folder.is_dir()
    paths = sorted(folder.glob("*.md"))
    problems = []
    for path in paths:
        text = path.read_text("utf-8")
        change = change_of_record(path.name)
        if change and "- mode: focused" in text.splitlines():
            found = record_problems(path.name, text, acceptance_text(change))
            problems += [f"{path.name}: {p}" for p in found]
    assert problems == []
