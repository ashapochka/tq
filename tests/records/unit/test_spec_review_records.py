"""Checks the spec-review records: the known-and-accepted list and the saved reports.

``openspec/spec-review-accepted.md`` lists the findings the user declined; every entry must
still point at real spec text. ``docs/reviews/spec-review/`` holds the saved reports; each
must have the shape the spec-review command writes. Like ``test_plan.py``, this file holds
the checkers, tests of the checkers on small samples, and tests of the real files.
"""

import re
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
ACCEPTED = ROOT / "openspec" / "spec-review-accepted.md"
REPORTS = ROOT / "docs" / "reviews" / "spec-review"
SPEC_REVIEWER = ROOT / ".claude" / "agents" / "spec-reviewer.md"

CATEGORIES = (
    "vacuous-scenario",
    "implementation-leak",
    "overlap-or-contradiction",
    "cohesion",
    "coverage-gap",
    "ambiguous-wording",
    "terminology-drift",
    "stale-purpose",
)
FIELDS = ("spec", "requirement", "category", "quote", "reason", "declined")
ENTRY_HEADING = re.compile(r"^### A-(\d+) \S")
FIELD_LINE = re.compile(r"^- (\w+): (.*)$")
SPEC_PATH = re.compile(r"^`(openspec/specs/[a-z][a-z0-9-]*/spec\.md)`$")
RESULT_LINE = re.compile(r"^Result: (pass|fail: .+)$")
CALIBRATION_SCOPES = ("calibration-seeded", "calibration-clean")
QUOTED = re.compile(r'^"(.+)"$')
DATE_START = re.compile(r"^(\d{4}-\d{2}-\d{2})\b")
REPORT_NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})-([a-z][a-z0-9]*(?:-[a-z0-9]+)*?)(?:-r\d+)?\.md$")


def _real_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _requirement_block(spec: str, requirement: str) -> str | None:
    """Return the text from the requirement's heading to the next ``## `` or ``### `` heading."""
    lines = spec.splitlines()
    heading = f"### Requirement: {requirement}"
    if heading not in lines:
        return None
    block = [heading]
    for line in lines[lines.index(heading) + 1 :]:
        if line.startswith(("### ", "## ")):
            break
        block.append(line)
    return "\n".join(block)


def _entries(text: str) -> list[tuple[str, list[str]]]:
    """Split the text under ``## Entries`` into ``(heading line, body lines)``.

    Every heading line after ``## Entries`` starts an entry, so a malformed one is reported.
    """
    entries: list[tuple[str, list[str]]] = []
    under_entries = False
    for line in text.splitlines():
        if line == "## Entries":
            under_entries = True
        elif under_entries and line.startswith("#"):
            entries.append((line, []))
        elif entries:
            entries[-1][1].append(line)
    return entries


def accepted_problems(text: str, root: Path) -> list[str]:
    """Return what is wrong with the known-and-accepted list, one string per broken rule."""
    if "## Entries" not in text.splitlines():
        return ["the heading '## Entries' is required"]
    problems: list[str] = []
    for position, (heading, body) in enumerate(_entries(text), 1):
        match = ENTRY_HEADING.match(heading)
        if match is None:
            problems.append(f"{heading}: the heading must be '### A-nn <title>'")
            continue
        name = f"A-{match.group(1)}"
        if int(match.group(1)) != position or len(match.group(1)) != 2:
            problems.append(f"{name}: entries are numbered A-01, A-02 ... in order, found {name}")
        fields = [m.groups() for m in map(FIELD_LINE.match, body) if m]
        if tuple(key for key, _ in fields) != FIELDS:
            problems.append(f"{name}: the fields must be {', '.join(FIELDS)} in that order")
            continue
        problems += _value_problems(name, dict(fields), root)
    return problems


def _value_problems(name: str, value: dict[str, str], root: Path) -> list[str]:
    """Check the values of one entry whose six fields are all there, in order."""
    problems: list[str] = []
    spec_match = SPEC_PATH.match(value["spec"])
    spec_file = root / spec_match.group(1) if spec_match else None
    spec_text: str | None = None
    if spec_file is not None and spec_file.is_file():
        spec_text = spec_file.read_text(encoding="utf-8")
    else:
        problems.append(f"{name}: spec is not a backticked path of an existing spec")
    scope: str | None = None
    if spec_text is not None:
        if value["requirement"] == "whole spec":
            scope = spec_text
        else:
            scope = _requirement_block(spec_text, value["requirement"])
            if scope is None:
                problems.append(f"{name}: requirement '{value['requirement']}' is not in the spec")
    if value["category"] not in CATEGORIES:
        problems.append(f"{name}: category '{value['category']}' is not a known category")
    quote = QUOTED.match(value["quote"])
    if scope is not None and (quote is None or quote.group(1) not in scope):
        problems.append(f"{name}: the quote is not in the requirement text")
    started = DATE_START.match(value["declined"])
    if started is None or not _real_date(started.group(1)):
        problems.append(f"{name}: declined must start with a real YYYY-MM-DD date")
    return problems


def report_problems(name: str, text: str) -> list[str]:
    """Return what is wrong with one saved spec-review report, given its file name."""
    problems: list[str] = []
    named = REPORT_NAME.match(name)
    if named is None or not _real_date(named.group(1)):
        problems.append(f"{name}: the name must be YYYY-MM-DD-<scope>.md with a real date")
    lines = text.splitlines()
    if named is not None and (not lines or lines[0] != f"# Spec review: {named[2]}, {named[1]}"):
        problems.append(f"{name}: the first line must be '# Spec review: {named[2]}, {named[1]}'")
    report = lines.index("## Report") if "## Report" in lines else -1
    decisions = lines.index("## Decisions") if "## Decisions" in lines else -1
    if report < 0 or decisions < report:
        problems.append(f"{name}: headings '## Report' then '## Decisions' are required")
        return problems
    bullets = [line.split(":")[0] for line in lines[:report] if line.startswith("- ")]
    if bullets != ["- run", "- specs", "- candidates"]:
        problems.append(f"{name}: the bullets must be run, specs, candidates in that order")
    if not any(line.strip() for line in lines[decisions + 1 :]):
        problems.append(f"{name}: Decisions is empty")
    elif named is not None and named[2] in CALIBRATION_SCOPES:
        last = [line for line in lines[decisions + 1 :] if line.strip()][-1]
        if last != "Decisions pending." and not RESULT_LINE.match(last):
            problems.append(
                f"{name}: a calibration report must end its Decisions with "
                "'Result: pass' or 'Result: fail: <why>'"
            )
    return problems


# --- tests of the accepted-list checker on small samples ------------------------------------

SPEC = """# demo Specification

## Purpose

Notes.

## Requirements

### Requirement: Add a note

The system SHALL store a note.

#### Scenario: Note added

- **WHEN** a note is added
- **THEN** it is listed

### Requirement: Pin a note

The system SHALL keep a pinned note first.
"""
GOOD_ENTRY = """### A-01 Storage wording
- spec: `openspec/specs/demo/spec.md`
- requirement: Add a note
- category: implementation-leak
- quote: "SHALL store a note"
- reason: the user accepts it
- declined: 2026-11-28, `docs/reviews/spec-review/2026-11-28-all.md` F-01
"""
GOOD_LIST = "# Spec review: known and accepted\n\n## Entries\n\n" + GOOD_ENTRY
SECOND_ENTRY = (
    GOOD_ENTRY.replace("A-01", "A-02")
    .replace("Add a note", "Pin a note")
    .replace("SHALL store a note", "pinned note first")
)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    spec = tmp_path / "openspec" / "specs" / "demo" / "spec.md"
    spec.parent.mkdir(parents=True)
    spec.write_text(SPEC, encoding="utf-8")
    return tmp_path


def broken(old: str, new: str) -> str:
    assert old in GOOD_LIST
    return GOOD_LIST.replace(old, new, 1)


def test_a_good_list_has_no_problems(root: Path) -> None:
    assert accepted_problems(GOOD_LIST + "\n" + SECOND_ENTRY, root) == []


def test_a_whole_spec_entry_may_quote_any_text_of_the_spec(root: Path) -> None:
    text = broken("requirement: Add a note", "requirement: whole spec").replace(
        "SHALL store a note", "keep a pinned note first"
    )
    assert accepted_problems(text, root) == []


def test_text_without_entries_has_no_problems(root: Path) -> None:
    assert accepted_problems("# Title\n\n## Entries\n\nNo entry yet.\n", root) == []


def test_a_malformed_entry_heading_is_found(root: Path) -> None:
    problems = accepted_problems(broken("### A-01 Storage wording", "### A-01"), root)
    assert problems == ["### A-01: the heading must be '### A-nn <title>'"]


def test_a_skipped_number_is_found(root: Path) -> None:
    problems = accepted_problems(broken("A-01", "A-02"), root)
    assert [p.split(":")[0] for p in problems] == ["A-02"]
    assert "numbered" in problems[0]


def test_a_repeated_number_is_found(root: Path) -> None:
    problems = accepted_problems(GOOD_LIST + "\n" + GOOD_ENTRY, root)
    assert [p.split(":")[0] for p in problems] == ["A-01"]
    assert "numbered" in problems[0]


def test_a_missing_field_is_found(root: Path) -> None:
    line = "- reason: the user accepts it\n"
    problems = accepted_problems(broken(line, ""), root)
    assert problems == ["A-01: the fields must be " + ", ".join(FIELDS) + " in that order"]


def test_fields_in_the_wrong_order_are_found(root: Path) -> None:
    first = "- spec: `openspec/specs/demo/spec.md`\n"
    second = "- requirement: Add a note\n"
    problems = accepted_problems(broken(first + second, second + first), root)
    assert [p.split(":")[0] for p in problems] == ["A-01"]
    assert "in that order" in problems[0]


def test_a_spec_that_does_not_exist_is_found(root: Path) -> None:
    problems = accepted_problems(broken("demo/spec.md", "gone/spec.md"), root)
    assert problems == ["A-01: spec is not a backticked path of an existing spec"]


def test_a_spec_path_without_backticks_is_found(root: Path) -> None:
    problems = accepted_problems(
        broken("`openspec/specs/demo/spec.md`", "openspec/specs/demo/spec.md"), root
    )
    assert problems == ["A-01: spec is not a backticked path of an existing spec"]


def test_a_requirement_that_does_not_exist_is_found(root: Path) -> None:
    problems = accepted_problems(broken("requirement: Add a note", "requirement: Gone"), root)
    assert problems == ["A-01: requirement 'Gone' is not in the spec"]


def test_an_unknown_category_is_found(root: Path) -> None:
    problems = accepted_problems(broken("implementation-leak", "bad-style"), root)
    assert problems == ["A-01: category 'bad-style' is not a known category"]


def test_a_quote_missing_from_the_requirement_is_found(root: Path) -> None:
    problems = accepted_problems(broken("SHALL store a note", "SHALL erase a note"), root)
    assert problems == ["A-01: the quote is not in the requirement text"]


def test_a_quote_from_another_requirement_is_found(root: Path) -> None:
    problems = accepted_problems(broken("SHALL store a note", "pinned note first"), root)
    assert problems == ["A-01: the quote is not in the requirement text"]


def test_a_quote_without_double_quotes_is_found(root: Path) -> None:
    problems = accepted_problems(broken('"SHALL store a note"', "SHALL store a note"), root)
    assert problems == ["A-01: the quote is not in the requirement text"]


def test_a_date_that_is_not_real_is_found(root: Path) -> None:
    problems = accepted_problems(broken("2026-11-28, ", "2026-13-45, "), root)
    assert problems == ["A-01: declined must start with a real YYYY-MM-DD date"]


def test_a_declined_line_without_a_date_is_found(root: Path) -> None:
    problems = accepted_problems(broken("2026-11-28, ", "yesterday, "), root)
    assert problems == ["A-01: declined must start with a real YYYY-MM-DD date"]


@pytest.mark.parametrize("heading", ["### A-1 Storage wording", "### A-001 Storage wording"])
def test_a_number_without_two_digits_is_found(root: Path, heading: str) -> None:
    problems = accepted_problems(broken("### A-01 Storage wording", heading), root)
    assert len(problems) == 1, problems
    assert "numbered" in problems[0]


@pytest.mark.parametrize(
    "path",
    [
        "openspec/specs/../../BACKLOG.md",
        "openspec/specs/demo/notes.md",
        "openspec/specs/demo/../demo/spec.md",
        "openspec/specs/Demo/spec.md",
    ],
)
def test_a_spec_path_that_is_not_a_spec_file_is_found(root: Path, path: str) -> None:
    (root / "BACKLOG.md").write_text("# Backlog\n", encoding="utf-8")
    (root / "openspec" / "specs" / "demo" / "notes.md").write_text(SPEC, encoding="utf-8")
    upper = root / "openspec" / "specs" / "Demo"
    upper.mkdir()
    (upper / "spec.md").write_text(SPEC, encoding="utf-8")
    problems = accepted_problems(broken("openspec/specs/demo/spec.md", path), root)
    assert problems == ["A-01: spec is not a backticked path of an existing spec"]


def test_a_spec_path_outside_the_specs_folder_is_found(root: Path) -> None:
    other = root / "other" / "spec.md"
    other.parent.mkdir()
    other.write_text(SPEC, encoding="utf-8")
    problems = accepted_problems(broken("openspec/specs/demo/spec.md", "other/spec.md"), root)
    assert problems == ["A-01: spec is not a backticked path of an existing spec"]


def test_a_named_requirement_in_an_empty_spec_is_found(root: Path) -> None:
    (root / "openspec" / "specs" / "demo" / "spec.md").write_text("", encoding="utf-8")
    problems = accepted_problems(GOOD_LIST, root)
    assert problems == ["A-01: requirement 'Add a note' is not in the spec"]


def test_a_malformed_heading_under_entries_is_found(root: Path) -> None:
    problems = accepted_problems(
        broken("### A-01 Storage wording", "### A01 Storage wording"), root
    )
    assert problems == ["### A01 Storage wording: the heading must be '### A-nn <title>'"]


@pytest.mark.parametrize("heading", ["#### A-01 Storage wording", "## A-01 Storage wording"])
def test_a_heading_of_another_level_under_entries_is_found(root: Path, heading: str) -> None:
    problems = accepted_problems(broken("### A-01 Storage wording", heading), root)
    assert problems == [f"{heading}: the heading must be '### A-nn <title>'"]


def test_a_list_without_the_entries_heading_is_found(root: Path) -> None:
    problems = accepted_problems(broken("## Entries\n\n", ""), root)
    assert problems == ["the heading '## Entries' is required"]


def test_an_indented_example_before_the_entries_is_not_an_entry(root: Path) -> None:
    text = "# Title\n\n    ### A-07 <short title>\n\n## Entries\n\n" + GOOD_ENTRY
    assert accepted_problems(text, root) == []


def test_the_spec_reviewer_agent_lists_exactly_the_categories_in_order() -> None:
    agent = SPEC_REVIEWER.read_text(encoding="utf-8")
    assert re.findall(r"^- `([^`]+)`:", agent, re.MULTILINE) == list(CATEGORIES)


def test_every_phrase_of_the_calibration_key_is_in_the_seeded_fixture() -> None:
    key = (REPORTS / "calibration-key.md").read_text(encoding="utf-8")
    fixture = ROOT / "tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md"
    spec = fixture.read_text(encoding="utf-8")
    phrases = [
        phrase
        for line in key.splitlines()
        if line.startswith("- K-")
        for phrase in re.findall(r'"([^"]+)"', line)
    ]
    assert len(phrases) >= 6
    assert [p for p in phrases if p not in spec] == []


def test_the_real_accepted_list_has_no_problems() -> None:
    assert ACCEPTED.is_file(), "openspec/spec-review-accepted.md does not exist"
    assert accepted_problems(ACCEPTED.read_text(encoding="utf-8"), ROOT) == []


# --- tests of the report checker on small samples -------------------------------------------

GOOD_NAME = "2026-11-28-improve-review-tooling.md"
GOOD_REPORT = """# Spec review: improve-review-tooling, 2026-11-28

- run: `[improve-review-tooling] spec review`, spec-reviewer, opus / medium
- specs: `openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 3, terminology 1

## Report

Verdict: fine.

## Decisions

F-01: dismissed: wording
"""


def changed(old: str, new: str) -> str:
    assert old in GOOD_REPORT
    return GOOD_REPORT.replace(old, new, 1)


def test_a_good_report_has_no_problems() -> None:
    assert report_problems(GOOD_NAME, GOOD_REPORT) == []


def test_a_report_waiting_for_decisions_and_a_suffixed_name_are_good() -> None:
    text = changed("F-01: dismissed: wording", "Decisions pending.").replace(
        "improve-review-tooling, 2026-11-28", "all, 2026-11-28"
    )
    assert report_problems("2026-11-28-all-r2.md", text) == []


def test_a_scope_that_ends_in_a_number_is_a_scope_not_a_round() -> None:
    name = "2026-12-04-close-spec-review-findings-2.md"
    text = GOOD_REPORT.replace(
        "improve-review-tooling, 2026-11-28", "close-spec-review-findings-2, 2026-12-04"
    )
    assert report_problems(name, text) == []


@pytest.mark.parametrize(
    "name",
    [
        "2026-11-28.md",
        "notes.md",
        "2026-11-28-Bad_Scope.md",
        "2026-13-45-all.md",
        "2026-11-28-all.txt",
    ],
)
def test_a_bad_report_name_is_found(name: str) -> None:
    problems = report_problems(name, GOOD_REPORT)
    assert any("the name must be" in p for p in problems), problems


def test_a_first_line_that_disagrees_with_the_name_is_found() -> None:
    text = changed("improve-review-tooling, 2026-11-28", "other, 2026-11-28")
    assert report_problems(GOOD_NAME, text) == [
        f"{GOOD_NAME}: the first line must be '# Spec review: improve-review-tooling, 2026-11-28'"
    ]


def test_a_date_in_the_first_line_that_disagrees_with_the_name_is_found() -> None:
    text = changed("tooling, 2026-11-28", "tooling, 2026-11-27")
    assert report_problems(GOOD_NAME, text) == [
        f"{GOOD_NAME}: the first line must be '# Spec review: improve-review-tooling, 2026-11-28'"
    ]


def test_a_missing_bullet_is_found() -> None:
    text = changed("- specs: `openspec/specs/demo/spec.md`\n", "")
    assert report_problems(GOOD_NAME, text) == [
        f"{GOOD_NAME}: the bullets must be run, specs, candidates in that order"
    ]


def test_bullets_in_the_wrong_order_are_found() -> None:
    run = "- run: `[improve-review-tooling] spec review`, spec-reviewer, opus / medium\n"
    specs = "- specs: `openspec/specs/demo/spec.md`\n"
    text = changed(run + specs, specs + run)
    assert report_problems(GOOD_NAME, text) == [
        f"{GOOD_NAME}: the bullets must be run, specs, candidates in that order"
    ]


def test_a_missing_report_heading_is_found() -> None:
    text = changed("## Report\n\nVerdict: fine.\n\n", "")
    assert report_problems(GOOD_NAME, text) == [
        f"{GOOD_NAME}: headings '## Report' then '## Decisions' are required"
    ]


def test_a_missing_decisions_heading_is_found() -> None:
    text = changed("## Decisions\n\nF-01: dismissed: wording\n", "")
    assert report_problems(GOOD_NAME, text) == [
        f"{GOOD_NAME}: headings '## Report' then '## Decisions' are required"
    ]


def test_headings_in_the_wrong_order_are_found() -> None:
    text = changed(
        "## Report\n\nVerdict: fine.\n\n## Decisions\n\nF-01: dismissed: wording\n",
        "## Decisions\n\nF-01: x\n\n## Report\n\nVerdict: fine.\n",
    )
    assert report_problems(GOOD_NAME, text) == [
        f"{GOOD_NAME}: headings '## Report' then '## Decisions' are required"
    ]


def test_empty_decisions_are_found() -> None:
    text = changed("F-01: dismissed: wording\n", "\n")
    assert report_problems(GOOD_NAME, text) == [f"{GOOD_NAME}: Decisions is empty"]


CALIBRATION_NAME = "2026-11-28-calibration-seeded.md"
CALIBRATION_REPORT = GOOD_REPORT.replace("improve-review-tooling, ", "calibration-seeded, ")
RESULT_MESSAGE = (
    f"{CALIBRATION_NAME}: a calibration report must end its Decisions with "
    "'Result: pass' or 'Result: fail: <why>'"
)


@pytest.mark.parametrize("result", ["Result: pass", "Result: fail: K-5 missed"])
def test_a_calibration_report_with_a_result_line_is_good(result: str) -> None:
    text = CALIBRATION_REPORT.replace("F-01: dismissed: wording", f"K-1: named by F-01\n{result}")
    assert report_problems(CALIBRATION_NAME, text) == []


@pytest.mark.parametrize(
    "decisions",
    [
        "K-1: named by F-01",
        "K-1: named by F-01\nResult: fail",
        "K-1: named by F-01\nResult: passed",
    ],
)
def test_a_calibration_report_without_a_result_line_is_found(decisions: str) -> None:
    text = CALIBRATION_REPORT.replace("F-01: dismissed: wording", decisions)
    assert report_problems(CALIBRATION_NAME, text) == [RESULT_MESSAGE]


def test_a_report_for_a_change_scope_that_starts_with_calibration_needs_no_result_line() -> None:
    name = "2026-11-28-calibration-tweaks.md"
    text = GOOD_REPORT.replace("improve-review-tooling, ", "calibration-tweaks, ")
    assert report_problems(name, text) == []


def test_a_calibration_clean_report_needs_a_result_line() -> None:
    name = "2026-11-28-calibration-clean.md"
    text = GOOD_REPORT.replace("improve-review-tooling, ", "calibration-clean, ")
    assert report_problems(name, text) == [
        f"{name}: a calibration report must end its Decisions with "
        "'Result: pass' or 'Result: fail: <why>'"
    ]


def test_a_calibration_report_with_a_result_line_that_is_not_last_is_found() -> None:
    text = CALIBRATION_REPORT.replace("F-01: dismissed: wording", "Result: pass\nNote: late")
    assert report_problems(CALIBRATION_NAME, text) == [RESULT_MESSAGE]


def test_a_calibration_report_waiting_for_decisions_needs_no_result_line() -> None:
    text = CALIBRATION_REPORT.replace("F-01: dismissed: wording", "Decisions pending.")
    assert report_problems(CALIBRATION_NAME, text) == []


def test_the_real_reports_have_no_problems() -> None:
    assert REPORTS.is_dir(), "docs/reviews/spec-review/ does not exist"
    reports = sorted(p for p in REPORTS.iterdir() if p.is_file() and p.name != "calibration-key.md")
    assert reports, "no saved report found"
    problems = [p for r in reports for p in report_problems(r.name, r.read_text(encoding="utf-8"))]
    assert problems == []
