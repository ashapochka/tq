"""Checks the performance review records (design D8): their sections and their proposals.

``records/team/retro/R-nn/performance-review.md`` is the saved review of retro R-nn, none yet;
the other material of a retro folder is ignored. ``review_problems`` is the
records check, defined here as the other records checks are; the sample records are text in this
module, each breaking sample changing one thing in the good one. These tests pass on creation by
design (the check lives in this module): a mutation of a sample shows each can fail.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
REAL_FOLDER = ROOT / "records" / "team" / "retro"
TITLE = re.compile(r"# Performance review R-\d+ \(\d{4}-\d{2}-\d{2}\)")
NO_PROPOSAL = "## {}: '### Proposals' has no proposal naming a B-nn and no '- none (<why>)' line"
HEADINGS = ["Evidence", "Evaluation", "Self-evaluation", "Judgement", "Proposals"]
PROPOSAL = re.compile(r"^- (?:.*\bB-\d+\b|none \(.+\)$)", re.MULTILINE)
HEADINGS_PROBLEM = (
    "## code-reviewer: the ### headings are not "
    "Evidence, Evaluation, Self-evaluation, Judgement, Proposals in order"
)
TITLE_PROBLEM = "the first line is not '# Performance review R-nn (<date>)'"
SUBJECT_PROBLEM = "no subject section ('## <subject>')"

GOOD = """# Performance review R-01 (2026-12-20)

## code-reviewer

### Evidence

Runs: 6 in 5 changes. Findings kept: 80 %. Trajectories: run a1 (calls 1-14), run a2.

### Evaluation

Strengths: finds the real defects early. Weak sides: rereads the same file (run a1, calls 4 and 9).

### Self-evaluation

The agent finds its reading habit sound and names no gap.

### Judgement

The two views differ on rereading: the reviewer holds it is waste.

### Proposals

- Tell the reviewer to read each file once (agent file; small, $1, 20 min) B-190.
- Add a line to the review skill about the diff size (skill; small, $1, 10 min) B-191.

## lead

### Evidence

The measures tables of the window and 3 stretches.

### Evaluation

Strengths: short turnarounds. Weak sides: long silent stretches.

### Self-evaluation

The Lead names the silent stretches too.

### Judgement

The two views agree.

### Proposals

- Start a timer note before long waits (a skill; small, $1, 15 min) B-192.
"""


def review_problems(text: str) -> list[str]:
    """Return what is wrong with one review record, one message per problem."""
    lines = text.splitlines()
    problems = []
    if not lines or not TITLE.fullmatch(lines[0]):
        problems.append(TITLE_PROBLEM)
    sections = re.split(r"^## ", text, flags=re.MULTILINE)[1:]
    if not sections:
        problems.append(SUBJECT_PROBLEM)
    for section in sections:
        subject = section.splitlines()[0]
        parts = re.split(r"^### ", section, flags=re.MULTILINE)[1:]
        names = [part.splitlines()[0] for part in parts]
        if names != HEADINGS:
            problems.append(
                f"## {subject}: the ### headings are not {', '.join(HEADINGS)} in order"
            )
            continue
        for name, part in zip(names, parts, strict=True):
            if not "\n".join(part.splitlines()[1:]).strip():
                problems.append(f"## {subject}: '### {name}' is empty")
        if not PROPOSAL.search(parts[-1]):
            problems.append(NO_PROPOSAL.format(subject))
    return problems


def folder_problems(folder: Path) -> list[str]:
    """Return the problems of every retro folder's review, each with its path; none if absent."""
    if not folder.is_dir():
        return []
    problems = []
    for path in sorted(folder.glob("*/performance-review.md")):
        label = f"{path.parent.name}/{path.name}"
        text = path.read_text(encoding="utf-8")
        problems += [f"{label}: {problem}" for problem in review_problems(text)]
        named = re.match(r"# Performance review (R-\d+) ", text)
        if named and named.group(1) != path.parent.name:
            problems.append(f"{label}: the title names {named.group(1)}, not the folder")
    return problems


def broken(old: str, new: str) -> str:
    assert old in GOOD
    return GOOD.replace(old, new, 1)


def test_the_good_record_has_no_problems() -> None:
    assert review_problems(GOOD) == []


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        pytest.param(
            "# Performance review R-01 (2026-12-20)",
            "# Review of the team",
            TITLE_PROBLEM,
            id="a wrong title",
        ),
        pytest.param("### Evaluation\n", "", HEADINGS_PROBLEM, id="a missing heading"),
        pytest.param(
            "### Evidence\n\nRuns: 6 in 5 changes. Findings kept: 80 %. "
            "Trajectories: run a1 (calls 1-14), run a2.\n\n### Evaluation",
            "### Evaluation",
            HEADINGS_PROBLEM,
            id="the first heading missing",
        ),
    ],
)
def test_a_record_breaking_a_structure_rule_fails_with_its_message(
    old: str, new: str, message: str
) -> None:
    assert message in review_problems(broken(old, new))


def test_headings_out_of_order_fail() -> None:
    text = GOOD.replace("### Judgement", "### Temp").replace("### Proposals", "### Judgement", 1)
    text = text.replace("### Temp", "### Proposals", 1)
    assert review_problems(text)[0].startswith("## code-reviewer: the ### headings are not")


def test_a_record_with_no_subject_section_fails() -> None:
    assert review_problems("# Performance review R-01 (2026-12-20)\n") == [SUBJECT_PROBLEM]


def test_an_empty_record_fails_on_both_rules() -> None:
    assert review_problems("") == [TITLE_PROBLEM, SUBJECT_PROBLEM]


def test_an_empty_heading_fails_and_names_the_subject_and_heading() -> None:
    text = broken("### Judgement\n\nThe two views agree.\n", "### Judgement\n\n")
    assert review_problems(text) == ["## lead: '### Judgement' is empty"]


def test_proposals_without_a_backlog_id_fail() -> None:
    old = "- Start a timer note before long waits (a skill; small, $1, 15 min) B-192."
    text = broken(old, "- Start a timer note before long waits.")
    assert review_problems(text) == [NO_PROPOSAL.format("lead")]


def test_a_subject_without_proposals_passes_with_the_none_line() -> None:
    # boundary guard: the check lives in this module, so it passes by design
    old = "- Start a timer note before long waits (a skill; small, $1, 15 min) B-192."
    text = broken(old, "- none (the evaluation found no gap worth a change)")
    assert review_problems(text) == []


def test_a_bare_none_in_proposals_fails() -> None:
    old = "- Start a timer note before long waits (a skill; small, $1, 15 min) B-192."
    text = broken(old, "None.")
    assert review_problems(text) == [NO_PROPOSAL.format("lead")]


def test_a_heading_other_than_the_five_inside_a_section_fails() -> None:
    # boundary guard: the check lives in this module, so it fails by design
    text = broken(
        "### Evidence\n\nThe measures",
        "### F-01 performance | minor\n\n### Evidence\n\nThe measures",
    )
    assert review_problems(text) == [
        "## lead: the ### headings are not "
        "Evidence, Evaluation, Self-evaluation, Judgement, Proposals in order"
    ]


def test_each_section_is_checked_on_its_own() -> None:
    text = broken("The two views agree.\n", "").replace("B-191", "later").replace("B-190", "later")
    assert review_problems(text) == [
        NO_PROPOSAL.format("code-reviewer"),
        "## lead: '### Judgement' is empty",
    ]


def write_review(folder: Path, retro: str, text: str) -> None:
    (folder / retro).mkdir()
    (folder / retro / "performance-review.md").write_text(text, encoding="utf-8")


def test_a_folder_that_is_absent_or_empty_passes(tmp_path: Path) -> None:
    assert folder_problems(tmp_path / "missing") == []
    assert folder_problems(tmp_path) == []


def test_other_retro_material_is_ignored(tmp_path: Path) -> None:
    (tmp_path / "R-07").mkdir()
    (tmp_path / "R-07" / "notes.md").write_text("", encoding="utf-8")
    write_review(tmp_path, "R-01", GOOD)
    assert folder_problems(tmp_path) == []


def test_a_folder_with_a_good_and_a_bad_review_names_the_bad_path(tmp_path: Path) -> None:
    write_review(tmp_path, "R-01", GOOD)
    write_review(tmp_path, "R-02", "")
    assert folder_problems(tmp_path) == [
        f"R-02/performance-review.md: {TITLE_PROBLEM}",
        f"R-02/performance-review.md: {SUBJECT_PROBLEM}",
    ]


def test_a_title_naming_another_retro_than_its_folder_fails(tmp_path: Path) -> None:
    write_review(tmp_path, "R-02", GOOD)
    assert folder_problems(tmp_path) == [
        "R-02/performance-review.md: the title names R-01, not the folder"
    ]


def test_the_real_folder_passes() -> None:
    assert folder_problems(REAL_FOLDER) == []
