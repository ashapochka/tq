"""Checks that the work plan (``PLAN.md``) and the backlog (``BACKLOG.md``) agree.

Every open backlog item is in the plan exactly once, no closed item is still in it, and
exactly one change is next or in progress. Like ``test_team_docs.py``, this file holds the
checker, tests of the checker on small samples, and a test of the real files.
"""

import re
from pathlib import Path

import pytest

from support.samples import broken

ROOT = Path(__file__).resolve().parents[3]
ITEM = re.compile(r"B-\d+")
WAVE_HEADING = re.compile(r"^## Wave \d+: ")
WAVE_HEADER = "| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |"
KINDS = ("team", "other")
SIZES = ("small", "medium", "large")
DASH = chr(0x2013)  # the en dash a done row holds for a change estimated before the rule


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


def _range_ok(value: str) -> bool:
    """Say whether a cell is ``<low>-<high>``, whole numbers, low <= high."""
    match = re.fullmatch(r"(\d+)-(\d+)", value)
    return match is not None and int(match[1]) <= int(match[2])


def _table_problems(plan: str) -> list[str]:
    """Check each wave table's header, then the estimate of each row not done."""
    problems: list[str] = []
    section = ""
    header_seen = False
    header_ok = False
    for line in plan.splitlines():
        if line.startswith("## "):
            section = line
            header_seen = False
        elif line.startswith("|") and WAVE_HEADING.match(section):
            cells = _cells(line)
            if not header_seen:
                header_seen = True
                header_ok = line.strip() == WAVE_HEADER
                if not header_ok:
                    problems.append(f"wave table header must be '{WAVE_HEADER}'")
            elif header_ok and not set("".join(cells)) <= {"-", ":"}:
                problems += _row_problems(cells)
    return problems


def _row_problems(cells: list[str]) -> list[str]:
    """Return the estimate problem of one wave row, unless it is done."""
    if cells[3].startswith("done"):
        return []
    size, kind, cost, minutes = cells[4], cells[5], cells[6], cells[7]
    problems: list[str] = []
    if not (size in SIZES and _range_ok(cost) and _range_ok(minutes)):
        problems.append(f"{cells[1]}: estimate missing or malformed (Size, Cost USD, Time min)")
    if kind not in KINDS:
        problems.append(f"{cells[1]}: kind missing or not team or other")
    return problems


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
    problems += _table_problems(plan)
    if next_rows != 1:
        problems.append(f"{next_rows} changes are next or in progress; exactly one must be")
    return problems


# --- tests of the checker on small samples --------------------------------------------------

# The sample plan's wide table rows must stay on one line, so the string is exempt from E501.
GOOD_PLAN = f"""# Work plan

## Wave 1: tooling

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 1 | old-change | B-01 (with B-02) | done (2026-11-27, abc1234) | {DASH} | {DASH} | {DASH} | {DASH} | Done |
| 2 | this-change | B-03, B-04 | in progress (2026-11-27) | medium | team | 12-22 | 25-50 | Working |
| 3 | later-change | B-05 | planned | small | other | 3-6 | 10-20 | Later |

## Wave 2: features

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 4 | other-change | B-06 | planned | large | team | 30-60 | 60-120 | Later still |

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
"""  # noqa: E501
OPEN = {"B-03", "B-04", "B-05", "B-06", "B-07", "B-08"}
CLOSED = {"B-01", "B-02"}


def swap(old: str, new: str) -> str:
    return broken(GOOD_PLAN, old, new)


def test_a_good_plan_has_no_problems() -> None:
    assert plan_problems(GOOD_PLAN, OPEN, CLOSED) == []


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
    plan = swap("| B-05 |", "| B-05, B-05 |").replace(
        "planned | small | other", "next | huge | other"
    )
    plan = plan.replace("| 3-6 |", "| 6-3 |")
    plan = plan.replace("| 60-120 |", f"| {DASH} |")
    problems = plan_problems(plan, OPEN | {"B-09", "B-10"}, CLOSED | {"B-06"})
    # Order: open, twice, closed, then the estimates (row order), then the next count.
    assert problems == [
        "B-09 is open but not in the plan",
        "B-10 is open but not in the plan",
        "B-05 is in the plan 2 times",
        "B-06 is closed but still in the plan",
        "later-change: estimate missing or malformed (Size, Cost USD, Time min)",
        "other-change: estimate missing or malformed (Size, Cost USD, Time min)",
        "2 changes are next or in progress; exactly one must be",
    ]


def test_only_the_first_item_of_a_bullet_counts_and_done_rows_do_not() -> None:
    # B-03 is mentioned in the second line of the bullet, and B-01 and B-02 sit in a done row.
    assert plan_problems(GOOD_PLAN, OPEN, set()) == []
    assert plan_problems(GOOD_PLAN, {"B-02"}, set()) == ["B-02 is open but not in the plan"]


@pytest.mark.parametrize(
    "plan",
    [
        pytest.param(
            swap("in progress (2026-11-27)", "next"), id="next is also a status that counts"
        ),
        pytest.param(
            # Covers `ITEM.findall(line)[:1]` in `_plan_ids`. Mutation: drop the `[:1]`.
            swap("- B-08 (a thing)", "- B-08 (a thing, see B-03)"),
            id="a second item named on a bullet's first line is not counted",
        ),
        pytest.param(
            swap(
                "| old-change | 2026-11-27 | abc1234 | B-01, B-02 |",
                "| old-change | x | y | B-05 |",
            ),
            id="the done table at the end is not part of the plan",
        ),
        pytest.param(
            swap("planned | small", "next-ish | small"),
            id="a status that only starts like next does not count",
        ),
        pytest.param(
            swap("## Done\n", "## Done\n\n| 9 | x | B-99 | next | y |\n"),
            id="rows outside the wave tables are not the plan",
        ),
        pytest.param(
            swap(f"| {DASH} | {DASH} | {DASH} | {DASH} |", "| huge | maybe | 9-1 | soon |"),
            id="a done row may hold anything in the estimate cells",
        ),
    ],
)
def test_an_edit_that_breaks_no_rule_has_no_problems(plan: str) -> None:
    assert plan_problems(plan, OPEN, CLOSED) == []


def test_a_closed_item_in_a_planned_row_is_found() -> None:
    plan = swap("| B-05 |", "| B-05, B-01 |")
    assert plan_problems(plan, OPEN, CLOSED) == ["B-01 is closed but still in the plan"]


@pytest.mark.parametrize(
    ("plan", "open_ids"),
    [
        pytest.param(swap("in progress (2026-11-27)", "planned"), OPEN, id="the row is planned"),
        pytest.param(
            # A done row's estimate cells hold dashes, which only a done row may.
            swap(
                "in progress (2026-11-27) | medium | team | 12-22 | 25-50",
                f"done (2026-11-27, abc1234) | {DASH} | {DASH} | {DASH} | {DASH}",
            ),
            OPEN - {"B-03", "B-04"},
            id="the row is done, with dashes for its estimate",
        ),
    ],
)
def test_no_next_change_is_found(plan: str, open_ids: set[str]) -> None:
    assert plan_problems(plan, open_ids, CLOSED) == [
        "0 changes are next or in progress; exactly one must be"
    ]


def test_two_next_changes_are_found() -> None:
    plan = swap("planned | small", "next | small")
    assert plan_problems(plan, OPEN, CLOSED) == [
        "2 changes are next or in progress; exactly one must be"
    ]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("| small |", "| tiny |"),  # bad size
        ("| small |", f"| {DASH} |"),  # size missing
        ("| 3-6 |", "| $3-6 |"),  # bad cost
        ("| 3-6 |", "| 3 |"),  # not a range
        ("| 3-6 |", "| 6-3 |"),  # cost low above high
        ("| 10-20 |", "| 20-10 |"),  # time low above high
        ("| 10-20 |", "| 10-x |"),  # bad time
    ],
)
def test_a_row_not_done_needs_a_size_a_cost_and_a_time(old: str, new: str) -> None:
    assert plan_problems(swap(old, new), OPEN, CLOSED) == [
        "later-change: estimate missing or malformed (Size, Cost USD, Time min)"
    ]


@pytest.mark.parametrize("kind", ["tiny", DASH, ""])
def test_a_row_not_done_needs_a_kind_of_team_or_other(kind: str) -> None:
    plan = swap("| small | other |", f"| small | {kind} |")
    assert plan_problems(plan, OPEN, CLOSED) == ["later-change: kind missing or not team or other"]


def test_a_wave_table_with_another_header_is_found_once_per_table() -> None:
    old_header = "| # | Change | Items | Status | What it gives |"
    plan = GOOD_PLAN.replace(WAVE_HEADER, old_header)
    assert plan_problems(plan, OPEN, CLOSED) == [f"wave table header must be '{WAVE_HEADER}'"] * 2
    one = swap(WAVE_HEADER, old_header)
    assert plan_problems(one, OPEN, CLOSED) == [f"wave table header must be '{WAVE_HEADER}'"]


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
