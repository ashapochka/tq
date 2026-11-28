"""Checks that the work plan (``PLAN.md``) and the backlog (``BACKLOG.md``) agree.

Every open backlog item is in the plan exactly once, no closed item is still in it, and
exactly one change is next or in progress. Like ``test_team_docs.py``, this file holds the
checker, tests of the checker on small samples, and a test of the real files.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ITEM = re.compile(r"B-\d+")
WAVE_HEADING = re.compile(r"^## Wave \d+: ")


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _plan_ids(plan: str) -> tuple[list[str], int]:
    """Return every ID in the plan, one entry per mention, and the number of next rows."""
    ids: list[str] = []
    next_rows = 0
    section = ""
    for line in plan.splitlines():
        if line.startswith("## "):
            section = line
            continue
        if line.startswith("- ") and section == "## Not yet placed":
            ids += ITEM.findall(line)[:1]
        elif line.startswith("|") and section == "## Parked":
            ids += ITEM.findall(_cells(line)[0])
        elif line.startswith("|") and WAVE_HEADING.match(section):
            cells = _cells(line)
            status = cells[3] if len(cells) > 3 else ""
            if status == "next" or status.startswith("in progress ("):
                next_rows += 1
            if not status.startswith("done"):
                ids += ITEM.findall(cells[2])
    return ids, next_rows


def plan_problems(plan: str, open_ids: set[str], closed_ids: set[str]) -> list[str]:
    """Return what is wrong with the plan, given the open and the closed backlog IDs.

    An ID is in the plan when it is in the Items cell of a wave row whose Status does not
    start with ``done``, in the Item cell of a Parked row, or the first ID of a bullet under
    "Not yet placed".
    """
    ids, next_rows = _plan_ids(plan)
    problems = [f"{i} is open but not in the plan" for i in sorted(open_ids) if i not in ids]
    problems += [
        f"{i} is in the plan {ids.count(i)} times" for i in sorted(open_ids) if ids.count(i) > 1
    ]
    problems += [f"{i} is closed but still in the plan" for i in sorted(closed_ids) if i in ids]
    if next_rows != 1:
        problems.append(f"{next_rows} changes are next or in progress; exactly one must be")
    return problems


# --- tests of the checker on small samples --------------------------------------------------

GOOD_PLAN = """# Work plan

## Wave 1: tooling

| # | Change | Items | Status | What it gives |
|---|---|---|---|---|
| 1 | old-change | B-01 (with B-02) | done (2026-11-27, abc1234) | Finished |
| 2 | this-change | B-03, B-04 | in progress (2026-11-27) | Working |
| 3 | later-change | B-05 | planned | Later |

## Wave 2: features

| # | Change | Items | Status | What it gives |
|---|---|---|---|---|
| 4 | other-change | B-06 | planned | Later still |

## Parked

| Item | Why parked | Comes back when |
|---|---|---|
| B-07 | Not now | something |

## Not yet placed

- B-08 (a thing), added by the user.
  A second line that mentions B-03.

## Done

| Change | Closed | Commit | Items |
|---|---|---|---|
| old-change | 2026-11-27 | abc1234 | B-01, B-02 |
"""
OPEN = {"B-03", "B-04", "B-05", "B-06", "B-07", "B-08"}
CLOSED = {"B-01", "B-02"}


def swap(old: str, new: str) -> str:
    assert old in GOOD_PLAN
    return GOOD_PLAN.replace(old, new, 1)


def test_a_good_plan_has_no_problems() -> None:
    assert plan_problems(GOOD_PLAN, OPEN, CLOSED) == []


def test_next_is_also_a_status_that_counts() -> None:
    plan = swap("in progress (2026-11-27)", "next")
    assert plan_problems(plan, OPEN, CLOSED) == []


def test_an_open_item_missing_from_the_plan_is_found() -> None:
    assert plan_problems(GOOD_PLAN, OPEN | {"B-09"}, CLOSED) == ["B-09 is open but not in the plan"]


@pytest.mark.parametrize(
    ("change", "twice"),
    [
        (("| B-05 |", "| B-05, B-06 |"), "B-06"),  # a second wave row
        (("| B-06 |", "| B-06, B-05 |"), "B-05"),  # a later wave
        (("| B-07 | Not now", "| B-05 | Not now"), "B-05"),  # the parked table
        (("- B-08 (a thing)", "- B-05 (a thing)"), "B-05"),  # the bullets
    ],
)
def test_an_item_in_the_plan_twice_is_found(change: tuple[str, str], twice: str) -> None:
    problems = plan_problems(swap(*change), OPEN, CLOSED)
    assert f"{twice} is in the plan 2 times" in problems


def test_the_count_and_the_order_of_the_problems_are_exact() -> None:
    plan = swap("| B-05 |", "| B-05, B-05 |").replace("planned | Later |", "next | Later |")
    problems = plan_problems(plan, OPEN | {"B-09", "B-10"}, CLOSED | {"B-06"})
    assert problems == [
        "B-09 is open but not in the plan",
        "B-10 is open but not in the plan",
        "B-05 is in the plan 2 times",
        "B-06 is closed but still in the plan",
        "2 changes are next or in progress; exactly one must be",
    ]


def test_only_the_first_item_of_a_bullet_counts_and_done_rows_do_not() -> None:
    # B-03 is mentioned in the second line of the bullet, and B-01 and B-02 sit in a done row.
    assert plan_problems(GOOD_PLAN, OPEN, set()) == []
    assert plan_problems(GOOD_PLAN, {"B-02"}, set()) == ["B-02 is open but not in the plan"]


def test_a_second_item_named_on_a_bullets_first_line_is_not_counted() -> None:
    # Covers `ITEM.findall(line)[:1]` in `_plan_ids`. Mutation: drop the `[:1]`.
    plan = swap("- B-08 (a thing)", "- B-08 (a thing, see B-03)")
    assert plan_problems(plan, OPEN, CLOSED) == []


def test_the_done_table_at_the_end_is_not_part_of_the_plan() -> None:
    plan = swap(
        "| old-change | 2026-11-27 | abc1234 | B-01, B-02 |", "| old-change | x | y | B-05 |"
    )
    assert plan_problems(plan, OPEN, CLOSED) == []


def test_a_closed_item_in_a_planned_row_is_found() -> None:
    plan = swap("| B-05 |", "| B-05, B-01 |")
    assert plan_problems(plan, OPEN, CLOSED) == ["B-01 is closed but still in the plan"]


@pytest.mark.parametrize("status", ["planned", "done (2026-11-27, abc1234)"])
def test_no_next_change_is_found(status: str) -> None:
    plan = swap("in progress (2026-11-27)", status)
    found = plan_problems(plan, OPEN if status == "planned" else OPEN - {"B-03", "B-04"}, CLOSED)
    assert found[-1] == "0 changes are next or in progress; exactly one must be"


def test_two_next_changes_are_found() -> None:
    plan = swap("planned | Later |", "next | Later |")
    assert plan_problems(plan, OPEN, CLOSED) == [
        "2 changes are next or in progress; exactly one must be"
    ]


def test_a_status_that_only_starts_like_next_does_not_count() -> None:
    plan = swap("planned | Later |", "next-ish | Later |")
    assert plan_problems(plan, OPEN, CLOSED) == []


def test_rows_outside_the_wave_tables_are_not_the_plan() -> None:
    plan = swap("## Done\n", "## Done\n\n| 9 | x | B-99 | next | y |\n")
    assert plan_problems(plan, OPEN, CLOSED) == []


# --- tests of the repository -----------------------------------------------------------------


def backlog_ids() -> tuple[set[str], set[str]]:
    """Return the IDs of the open items and of the done items of ``BACKLOG.md``."""
    text = (ROOT / "BACKLOG.md").read_text(encoding="utf-8")
    open_part, done_part = text.split("## Open", 1)[1].split("## Done", 1)
    heading = re.compile(r"^### (B-\d+) ", re.MULTILINE)
    return set(heading.findall(open_part)), set(heading.findall(done_part))


def test_the_real_plan_holds_every_open_item_once_and_one_next_change() -> None:
    open_ids, closed_ids = backlog_ids()
    assert open_ids, "BACKLOG.md has no open item"
    plan = (ROOT / "PLAN.md").read_text(encoding="utf-8")
    assert plan_problems(plan, open_ids, closed_ids) == []
