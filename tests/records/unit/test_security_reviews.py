"""Checks the security review records (design D5 of add-security-architect).

``docs/reviews/security/<date>-<scope>.md`` is one saved review. ``review_problems`` is the
records check, defined here as the other records checks are; the sample record is text in this
module, each breaking sample changing one thing in the good one. The check tests pass on creation
by design: a mutation of a sample shows each can fail. The real folder's records must pass the
format check here; how the acceptance report settles their blockers is checked in
``tests/shared/unit/test_security_reviews_shared.py``.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
# The written path: the area rule keeps a records test from importing scripts/ (the map key
# "security reviews" is read in the shared test).
REAL_FOLDER = ROOT / "docs" / "reviews" / "security"
TITLE = re.compile(r"# Security review: .+, \d{4}-\d{2}-\d{2}")
RUN = re.compile(r"- run: `\S+ security review`, security-architect, .+")
MODE = re.compile(r"- mode: (?:full|focused)")
SCAN = re.compile(r"- history scan: .+")
FINDING = re.compile(r"^### (F-\d+) ", re.MULTILINE)
DECISION = re.compile(
    r"(F-\d+): (?:accepted, fixed in .+|accepted, becomes B-\d+|waived by the user|dismissed: .+)"
)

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


def review_problems(text: str) -> list[str]:
    """Return what is wrong with one security review record."""
    lines = text.splitlines()
    problems = []
    if not lines or not TITLE.fullmatch(lines[0]):
        problems.append("the first line is not '# Security review: <scope>, <date>'")
    head = [line for line in lines[1:] if line.startswith("- ")][:3]
    patterns = [RUN, MODE, SCAN]
    if len(head) < 3 or not all(p.fullmatch(h) for p, h in zip(patterns, head, strict=True)):
        problems.append("the lines run, mode (full|focused), history scan are missing or wrong")
    headings = [line for line in lines if line.startswith("## ")]
    if headings[:1] != ["## Report"] or headings[-1:] != ["## Decisions"] or len(headings) < 2:
        problems.append("the ## headings are not Report, Decisions in order")
        return problems
    report, decisions = text.split("\n## Decisions", 1)
    body = [line for line in decisions.splitlines()[1:] if line.strip()]
    if body != ["Decisions pending."]:
        problems += decision_problems(report, body)
    return problems


def decision_problems(report: str, body: list[str]) -> list[str]:
    """Return what is wrong with the lines under Decisions, against the report's findings."""
    problems = []
    decided = []
    for line in body:
        match = DECISION.fullmatch(line)
        if match:
            decided.append(match.group(1))
        else:
            problems.append(f"Decisions: not an allowed line: {line}")
    if len(decided) != len(set(decided)):
        problems.append("Decisions: a finding is decided more than once")
    if set(decided) != set(FINDING.findall(report)):
        problems.append("Decisions: the findings decided are not the findings the report names")
    return problems


def broken(old: str, new: str) -> str:
    assert old in GOOD
    return GOOD.replace(old, new, 1)


def test_the_good_record_has_no_problems() -> None:
    assert review_problems(GOOD) == []


@pytest.mark.parametrize(
    ("old", "new"),
    [
        pytest.param("# Security review: demo, 2026-12-11", "# Review", id="a wrong title"),
        pytest.param("- mode: focused\n", "", id="a missing mode line"),
        pytest.param("- mode: focused", "- mode: partial", id="a mode that is not allowed"),
        pytest.param(
            "- mode: focused\n- history scan: no leaks found",
            "- history scan: no leaks found\n- mode: focused",
            id="lines out of order",
        ),
        pytest.param("## Decisions", "## Verdict", id="a missing Decisions heading"),
        pytest.param("## Report", "## Summary", id="a missing Report heading"),
        pytest.param(
            "## Report\n",
            "## Decisions\n\nDecisions pending.\n\n## Report\n",
            id="swapped sections",
        ),
    ],
)
def test_a_record_breaking_a_structure_rule_fails(old: str, new: str) -> None:
    assert review_problems(broken(old, new)) != []


def test_headings_of_the_agents_report_between_report_and_decisions_pass() -> None:
    # rules out: the check refusing the report's own ## headings (D5)
    inner = "## Scope\n\nx\n\n## Findings\n\n### F-01 secrets"
    assert review_problems(broken("### F-01 secrets", inner)) == []


def test_decisions_pending_alone_passes() -> None:
    old = "F-01: accepted, fixed in demo\nF-02: dismissed: a test value\n"
    assert review_problems(broken(old, "Decisions pending.\n")) == []


def test_decisions_pending_with_another_line_fails() -> None:
    assert review_problems(broken("F-02: dismissed: a test value", "Decisions pending.")) != []


@pytest.mark.parametrize(
    "line",
    [
        "F-02: accepted, becomes B-12",
        "F-02: waived by the user",
        "F-02: accepted, fixed in other-change",
    ],
)
def test_each_allowed_decision_form_passes(line: str) -> None:
    assert review_problems(broken("F-02: dismissed: a test value", line)) == []


UNDECIDED = "Decisions: the findings decided are not the findings the report names"


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        pytest.param(
            "F-02: dismissed: a test value",
            "F-02: dismissed: a test value\nF-01: waived by the user",
            ["Decisions: a finding is decided more than once"],
            id="decided twice",
        ),
        pytest.param(
            "F-02: dismissed: a test value",
            "F-02: dismissed: a test value\nNote: x",
            ["Decisions: not an allowed line: Note: x"],
            id="not an allowed line",
        ),
        pytest.param("F-02: dismissed: a test value\n", "", [UNDECIDED], id="left undecided"),
        pytest.param("F-02: dismissed", "F-09: dismissed", [UNDECIDED], id="not in the report"),
    ],
)
def test_a_record_breaking_a_decision_rule_gives_its_exact_problem(
    old: str, new: str, expected: list[str]
) -> None:
    assert review_problems(broken(old, new)) == expected


def test_the_real_records_have_no_problems() -> None:
    # passes by design: the real records follow the format today
    paths = sorted(REAL_FOLDER.glob("*.md")) if REAL_FOLDER.is_dir() else []
    problems = []
    for path in paths:
        problems += [f"{path.name}: {p}" for p in review_problems(path.read_text("utf-8"))]
    assert problems == []
