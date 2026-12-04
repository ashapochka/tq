"""Checks that the QA files are well formed: scenarios, areas, the defect log and the run log.

The checkers are tested on small samples first, so that a checker that checks nothing
would fail here, and then run on the real ``qa/`` folder.
"""

import json
import os
import re
import stat
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest

from qa_lib.defects import Defect, blocking, parse_defects
from qa_lib.files import (
    QA_BUSY_TIMEOUT_SECONDS,
    install_tq,
    load_scenarios,
    shorten_busy_timeout,
)
from qa_lib.locations import SandboxError
from qa_lib.model import Scenario, ScenarioError
from qa_lib.selection import Areas, select
from qa_lib.slow_set import slow_set_problems
from support.commit_hashes import CommitExists, commits_problem, git_commit_exists
from support.qa_fakes import fake_command
from support.repo_files import tracked_files

ROOT = Path(__file__).resolve().parents[3]
QA = ROOT / "qa"
SEVERITIES = {"crash", "wrong", "rough"}
STATUSES = {"open", "fixed", "verified", "wontfix"}
REQUIRED = ("severity", "status", "found", "repro", "expected", "actual", "scenario")
LOG_HEADING = re.compile(r"^## (R-\d{2,}) (\d{4}-\d{2}-\d{2}) \| trigger: (.+) \| commit: (\S+)$")


def check_defects(
    defects: list[Defect],
    scenarios: list[Scenario],
    archived: list[str],
    open_backlog: Mapping[str, str],
    commit_exists: CommitExists = git_commit_exists,
    in_progress: list[str] | None = None,
) -> list[str]:
    """List what is wrong with the defect log.

    ``archived`` names the archived changes and ``in_progress`` the changes not yet archived:
    a fix is recorded before its archive, but only an archived change's fix needs ``commits``.
    """
    by_id = {scenario.id: scenario for scenario in scenarios}
    problems: list[str] = []
    seen: set[str] = set()
    for defect in defects:
        if defect.id in seen:
            problems.append(f"{defect.id}: duplicate ID")
        seen.add(defect.id)
        problems += _defect_problems(
            defect, by_id, (archived, in_progress or []), open_backlog, commit_exists
        )
    return problems


def _defect_problems(
    defect: Defect,
    scenarios: dict[str, Scenario],
    changes: tuple[list[str], list[str]],
    open_backlog: Mapping[str, str],
    commit_exists: CommitExists,
) -> list[str]:
    archived, in_progress = changes
    where = defect.id
    problems = [f"{where}: missing '{key}'" for key in REQUIRED if not defect.fields.get(key)]
    if defect.severity and defect.severity not in SEVERITIES:
        problems.append(f"{where}: severity '{defect.severity}' is not one of {sorted(SEVERITIES)}")
    if defect.status and defect.status not in STATUSES:
        problems.append(f"{where}: status '{defect.status}' is not one of {sorted(STATUSES)}")
    scenario = scenarios.get(defect.scenario)
    if defect.scenario and scenario is None:
        problems.append(f"{where}: scenario {defect.scenario} does not exist")
    if scenario is not None:
        problems += _known_problems(defect, scenario)
    problems += _escaped_problems(defect, archived)
    problems += _status_problems(defect, archived + in_progress)
    problems += _commits_problems(defect, commit_exists, _is_archived(defect, archived))
    problems += _link_problems(defect, archived, in_progress, open_backlog)
    return problems


FIRST_ESCAPED_DEFECT = 14


def _escaped_problems(defect: Defect, archived: list[str]) -> list[str]:
    """A defect from D-14 on says which archived change let it through, or 'none' (B-117)."""
    number = re.fullmatch(r"D-(\d+)", defect.id)
    if number is None or int(number.group(1)) < FIRST_ESCAPED_DEFECT:
        return []
    value = defect.fields.get("escaped")
    if not value:
        return [
            f"{defect.id}: a defect from D-14 on needs 'escaped: <archived change>' or "
            "'escaped: none' (B-117)"
        ]
    if value != "none" and not _names_change(value, archived):
        return [f"{defect.id}: 'escaped' must name an archived change or 'none', not '{value}'"]
    return []


def _names_change(name: str, changes: list[str]) -> bool:
    """Tell whether ``name`` is one of ``changes``, exactly or without its date prefix."""
    return bool(name) and any(
        c == name or re.fullmatch(r"\d{4}-\d{2}-\d{2}-" + re.escape(name), c) for c in changes
    )


def _link_problems(
    defect: Defect, archived: list[str], in_progress: list[str], open_backlog: Mapping[str, str]
) -> list[str]:
    """Every outstanding defect names the work that will settle it (B-36)."""
    where = defect.id
    deferred = defect.fields.get("deferred")
    fixing = defect.fields.get("fixing")
    problems = []
    if defect.status == "open":
        if not deferred and not fixing:
            problems.append(
                f"{where}: an open defect needs 'deferred: B-nn' or "
                "'fixing: <change in progress>' (B-36)"
            )
        if deferred and fixing:
            problems.append(f"{where}: an open defect has 'deferred' or 'fixing', not both")
        if fixing and not _names_change(fixing, in_progress):
            problems.append(f"{where}: 'fixing' must name a change in progress, not '{fixing}'")
    elif fixing:
        problems.append(f"{where}: 'fixing' belongs on an open defect, not '{defect.status}'")
    waits_for_qa = defect.status == "fixed" and _is_archived(defect, archived)
    if waits_for_qa and not deferred:
        problems.append(
            f"{where}: a fixed defect of an archived change waits for QA and needs "
            "'deferred: B-nn' (B-36)"
        )
    return problems + _deferred_problems(where, deferred, open_backlog)


def _deferred_problems(
    where: str, deferred: str | None, open_backlog: Mapping[str, str]
) -> list[str]:
    """``deferred`` names an open backlog item whose text mentions the defect."""
    if not deferred:
        return []
    if deferred not in open_backlog:
        return [f"{where}: 'deferred' must name an open backlog item, not '{deferred}'"]
    if not re.search(rf"{re.escape(where)}(?!\d)", open_backlog[deferred]):
        return [f"{where}: backlog item {deferred} does not mention {where}"]
    return []


def _status_problems(defect: Defect, archived: list[str]) -> list[str]:
    """A fixed or verified defect names its archived change; a wontfix one says why."""
    problems = []
    if defect.status in ("fixed", "verified") and not _is_archived(defect, archived):
        name = defect.fields.get("fixed-in", "")
        problems.append(f"{defect.id}: 'fixed-in' must name an archived change, not '{name}'")
    if defect.status == "wontfix" and not defect.fields.get("reason"):
        problems.append(f"{defect.id}: a wontfix defect needs a 'reason'")
    return problems


def _is_archived(defect: Defect, archived: list[str]) -> bool:
    """Tell whether the change named by ``fixed-in`` is archived."""
    name = defect.fields.get("fixed-in", "")
    return _names_change(name, archived)


def _commits_problems(
    defect: Defect, commit_exists: CommitExists, change_archived: bool
) -> list[str]:
    """Only a fixed or verified defect may have ``commits``; one of an archived change needs it."""
    value = defect.fields.get("commits")
    fixed = defect.status in ("fixed", "verified")
    if value is None:
        if fixed and change_archived:
            return [f"{defect.id}: a defect fixed in an archived change needs 'commits' (L-30)"]
        return []
    if not fixed:
        return [
            f"{defect.id}: 'commits' belongs on a fixed or verified defect, not {defect.status!r}"
        ]
    problem = commits_problem(value, commit_exists)
    return [f"{defect.id}: commits {problem}"] if problem else []


def _known_problems(defect: Defect, scenario: Scenario) -> list[str]:
    """An open or wontfix defect's scenario is tagged ``@known``; a fixed one is not."""
    should_be_known = defect.status in ("open", "wontfix")
    if should_be_known and scenario.known != defect.id:
        return [f"{defect.id}: scenario {scenario.id} must carry '@known {defect.id}'"]
    if not should_be_known and scenario.known is not None:
        return [f"{defect.id}: scenario {scenario.id} still carries '@known {scenario.known}'"]
    return []


def check_scenarios(scenarios: list[Scenario], areas: Areas) -> list[str]:
    """Every scenario has an origin and only known tags; every area has a scenario."""
    known = _all_areas(areas)
    problems = []
    for scenario in scenarios:
        if "origin" not in scenario.meta:
            problems.append(f"{scenario.id}: missing '- origin: ...'")
        problems += [
            f"{scenario.id}: tag '{tag}' is not an area in areas.json"
            for tag in scenario.tags
            if tag not in known
        ]
    used = {tag for scenario in scenarios for tag in scenario.tags}
    problems += [f"area '{area}' has no scenario" for area in sorted(known - used)]
    return problems


def _all_areas(areas: Areas) -> set[str]:
    groups = [*areas.paths.values(), *areas.capabilities.values(), *areas.widen.values()]
    return (
        {tag for group in groups for tag in group}
        | set(areas.always)
        | {tag for tags in areas.widen for tag in [tags]}
    )


def check_log(text: str) -> list[str]:
    """Run-log headings have the agreed shape, unique and ascending IDs."""
    problems = []
    last = 0
    for line in text.splitlines():
        if not line.startswith("## "):
            continue
        match = LOG_HEADING.match(line)
        if match is None:
            problems.append(f"bad run heading: {line!r}")
            continue
        number = int(match.group(1)[2:])
        if number <= last:
            problems.append(f"{match.group(1)}: run IDs must increase")
        last = number
    return problems


# --- the checkers on samples ------------------------------------------------------------


def scenario(id: str, known: str | None = None, origin: bool = True, *tags: str) -> Scenario:
    return Scenario(
        id, "t", list(tags or ["smoke"]), "t.md", 1, {"origin": "x"} if origin else {}, known=known
    )


def defect(**fields: str) -> Defect:
    base = {
        "severity": "crash",
        "status": "open",
        "found": "pre-existing",
        "repro": "tq x",
        "expected": "a",
        "actual": "b",
        "scenario": "QA-001",
    }
    base.update(fields)
    return Defect("D-01", "Title", base)


FULL_A = "0123456789abcdef0123456789abcdef01234567"
FULL_B = "89abcdef0123456789abcdef0123456789abcdef"
FULL_UNKNOWN = "fedcba9876543210fedcba9876543210fedcba98"
KNOWN_COMMITS = {FULL_A, FULL_B}


def problems_of(
    *defects: Defect,
    known: str | None = "D-01",
    open_backlog: Mapping[str, str] | None = None,
    every_hash_exists: bool = False,
) -> list[str]:
    """Check defects.

    The change ``a-fix`` is archived; ``new-fix`` is in progress. Only two hashes name a
    commit, unless ``every_hash_exists``.
    """
    exists: CommitExists = (lambda _name: True) if every_hash_exists else KNOWN_COMMITS.__contains__
    return check_defects(
        list(defects),
        [scenario("QA-001", known)],
        ["2026-11-25-a-fix"],
        dict(open_backlog or {}),
        exists,
        in_progress=["new-fix"],
    )


def test_a_well_formed_open_defect_has_no_problems() -> None:
    assert problems_of(defect(fixing="new-fix")) == []
    assert problems_of(defect(deferred="B-18"), open_backlog=B18_MENTIONS) == []


def numbered_problems(number: int, **fields: str) -> list[str]:
    """Problems of an open defect D-<number> whose scenario is known by that ID."""
    base = defect(fixing="new-fix", **fields)
    name = f"D-{number:02d}"
    return problems_of(Defect(name, base.title, base.fields), known=name)


def test_a_defect_from_d14_on_without_escaped_is_refused() -> None:
    assert numbered_problems(14) == [
        "D-14: a defect from D-14 on needs 'escaped: <archived change>' or 'escaped: none' (B-117)"
    ]


def test_escaped_must_be_none_or_an_archived_change() -> None:
    assert numbered_problems(14, escaped="none") == []
    assert numbered_problems(15, escaped="a-fix") == []
    assert numbered_problems(15, escaped="new-fix") == [
        "D-15: 'escaped' must name an archived change or 'none', not 'new-fix'"
    ]


def test_a_defect_before_d14_needs_no_escaped() -> None:
    assert numbered_problems(13) == []


def test_missing_fields_and_bad_values_are_reported() -> None:
    found = problems_of(defect(repro="", severity="huge", status="stuck"))
    assert any("missing 'repro'" in p for p in found)
    assert any("severity 'huge'" in p for p in found)
    assert any("status 'stuck'" in p for p in found)


def test_duplicate_ids_are_reported() -> None:
    assert any("duplicate" in p for p in problems_of(defect(), defect()))


def test_the_scenario_must_exist_and_must_be_known_while_the_defect_is_open() -> None:
    assert any("does not exist" in p for p in problems_of(defect(scenario="QA-999")))
    assert any("@known D-01" in p for p in problems_of(defect(), known=None))


def test_a_fixed_defect_names_an_archived_change_and_drops_the_known_tag() -> None:
    fixed = defect(status="fixed", commits=FULL_A, deferred="B-18", **{"fixed-in": "a-fix"})
    assert problems_of(fixed, known=None, open_backlog=B18_MENTIONS) == []
    assert any("fixed-in" in p for p in problems_of(defect(status="verified"), known=None))
    assert any(
        "fixed-in" in p
        for p in problems_of(defect(status="fixed", **{"fixed-in": "nope"}), known=None)
    )
    assert any(
        "still carries" in p for p in problems_of(fixed, known="D-01", open_backlog=B18_MENTIONS)
    )


def test_a_fixed_or_verified_defect_names_its_commits_as_full_hashes() -> None:
    for status in ("fixed", "verified"):
        for commits in (FULL_A, f"{FULL_A}, {FULL_B}"):
            named = defect(status=status, commits=commits, deferred="B-18", **{"fixed-in": "a-fix"})
            assert problems_of(named, known=None, open_backlog=B18_MENTIONS) == []


@pytest.mark.parametrize("status", ["fixed", "verified"])
def test_a_defect_fixed_in_an_archived_change_needs_commits(status: str) -> None:
    none = defect(status=status, **{"fixed-in": "a-fix"})
    found = problems_of(none, known=None)
    assert any("D-01" in p and "needs 'commits'" in p for p in found), found


@pytest.mark.parametrize("status", ["fixed", "verified"])
def test_a_defect_fixed_in_a_change_still_in_progress_may_have_no_commits(status: str) -> None:
    none = defect(status=status, **{"fixed-in": "new-fix"})
    assert problems_of(none, known=None) == []
    named = defect(status=status, commits=FULL_A, **{"fixed-in": "new-fix"})
    assert problems_of(named, known=None) == []


def test_commits_on_a_defect_that_is_not_fixed_or_verified_is_refused() -> None:
    for status in ("open", "wontfix"):
        found = problems_of(defect(status=status, commits=FULL_A, reason="x"))
        assert any("D-01" in p and "'commits' belongs on a fixed or verified" in p for p in found)


def test_a_defect_refuses_a_commits_value_that_is_not_a_list_of_full_hashes() -> None:
    for bad in ("", "abc1234", "abc123", "ABC" + FULL_A[3:], f"{FULL_A},{FULL_B}", f"{FULL_A}, ",
                "HEAD", FULL_A[:39], FULL_A[:12], "0" * 41):  # fmt: skip
        fixed = defect(status="fixed", commits=bad, **{"fixed-in": "a-fix"})
        found = problems_of(fixed, known=None, every_hash_exists=True)
        assert any("D-01: commits " in p and "must be 40 lowercase hex" in p for p in found), (
            f"{bad!r}: {found}"
        )


def test_a_defect_refuses_a_hash_that_names_no_commit() -> None:
    fixed = defect(status="fixed", commits=f"{FULL_A}, {FULL_UNKNOWN}", **{"fixed-in": "a-fix"})
    found = problems_of(fixed, known=None)
    assert any(f"'{FULL_UNKNOWN}' names no commit" in p for p in found)


def test_wontfix_needs_a_reason_and_keeps_its_known_tag() -> None:
    assert any("reason" in p for p in problems_of(defect(status="wontfix")))
    assert problems_of(defect(status="wontfix", reason="by design")) == []


def test_deferred_names_an_open_backlog_item() -> None:
    assert any("deferred" in p for p in problems_of(defect(deferred="B-18")))
    assert problems_of(defect(deferred="B-18"), open_backlog=B18_MENTIONS) == []


# --- every outstanding defect names its work (B-36) -----------------------------------------

B18_MENTIONS = {"B-18": "Fix the thing that D-01 shows"}
NEITHER = "D-01: an open defect needs 'deferred: B-nn' or 'fixing: <change in progress>' (B-36)"
ARCHIVED_NEEDS_DEFERRED = (
    "D-01: a fixed defect of an archived change waits for QA and needs 'deferred: B-nn' (B-36)"
)


def archived_fix(**fields: str) -> Defect:
    """A fixed defect of the archived change ``a-fix``, with commits."""
    return defect(status="fixed", commits=FULL_A, **{"fixed-in": "a-fix"}, **fields)


def test_an_open_defect_with_neither_deferred_nor_fixing_is_refused() -> None:
    assert problems_of(defect()) == [NEITHER]


def test_an_open_defect_with_both_deferred_and_fixing_is_refused() -> None:
    both = defect(deferred="B-18", fixing="new-fix")
    assert problems_of(both, open_backlog=B18_MENTIONS) == [
        "D-01: an open defect has 'deferred' or 'fixing', not both"
    ]


def test_an_open_defect_may_name_a_change_in_progress() -> None:
    assert problems_of(defect(fixing="new-fix")) == []


@pytest.mark.parametrize("name", ["a-fix", "nope", "fix", "new", "ew-fix"])
def test_fixing_must_name_a_change_in_progress(name: str) -> None:
    assert problems_of(defect(fixing=name)) == [
        f"D-01: 'fixing' must name a change in progress, not '{name}'"
    ]


@pytest.mark.parametrize("status", ["fixed", "wontfix"])
def test_fixing_belongs_on_an_open_defect(status: str) -> None:
    other = defect(status=status, fixing="new-fix", reason="by design", **{"fixed-in": "new-fix"})
    assert problems_of(other, known="D-01" if status == "wontfix" else None) == [
        f"D-01: 'fixing' belongs on an open defect, not '{status}'"
    ]


def test_a_fixed_defect_of_an_archived_change_needs_deferred() -> None:
    assert problems_of(archived_fix(), known=None) == [ARCHIVED_NEEDS_DEFERRED]
    kept = archived_fix(deferred="B-18")
    assert problems_of(kept, known=None, open_backlog=B18_MENTIONS) == []


@pytest.mark.parametrize("name", ["a-fix", "2026-11-25-a-fix"])
def test_fixed_in_names_an_archived_change_exactly_or_after_its_date(name: str) -> None:
    fixed = defect(status="fixed", commits=FULL_A, deferred="B-18", **{"fixed-in": name})
    assert problems_of(fixed, known=None, open_backlog=B18_MENTIONS) == []


@pytest.mark.parametrize("name", ["fix", "a", "-fix", "5-a-fix"])
@pytest.mark.parametrize("status", ["fixed", "verified"])
def test_fixed_in_naming_only_a_part_of_an_archived_change_is_refused(
    status: str, name: str
) -> None:
    # F-05: a suffix match accepted `fix` for `2026-11-25-a-fix`.
    part = defect(status=status, commits=FULL_A, **{"fixed-in": name})
    found = problems_of(part, known=None)
    assert f"D-01: 'fixed-in' must name an archived change, not '{name}'" in found


def test_a_verified_defect_of_an_archived_change_needs_no_deferred() -> None:
    verified = defect(status="verified", commits=FULL_A, **{"fixed-in": "a-fix"})
    assert problems_of(verified, known=None) == []


def test_deferred_names_an_open_backlog_item_that_mentions_the_defect() -> None:
    elsewhere = {"B-18": "Something about D-02 only"}
    assert problems_of(defect(deferred="B-18"), open_backlog=elsewhere) == [
        "D-01: backlog item B-18 does not mention D-01"
    ]
    assert problems_of(defect(deferred="B-18"), open_backlog=B18_MENTIONS) == []


@pytest.mark.parametrize("text", ["Only D-010 is named here", "Only D-011 and D-100"])
def test_an_item_naming_only_a_longer_defect_id_does_not_mention_the_defect(text: str) -> None:
    found = problems_of(defect(deferred="B-18"), open_backlog={"B-18": text})
    assert found == ["D-01: backlog item B-18 does not mention D-01"]


@pytest.mark.parametrize("text", ["D-01", "see D-01.", "(D-01)", "D-01, D-02", "D-01\nnext"])
def test_an_item_naming_the_defect_as_a_whole_id_mentions_it(text: str) -> None:
    assert problems_of(defect(deferred="B-18"), open_backlog={"B-18": text}) == []


def test_a_deferred_item_that_is_not_open_gets_only_the_not_open_problem() -> None:
    assert problems_of(defect(deferred="B-99"), open_backlog=B18_MENTIONS) == [
        "D-01: 'deferred' must name an open backlog item, not 'B-99'"
    ]


def test_an_open_crash_defect_with_only_fixing_still_blocks_archive() -> None:
    assert [d.id for d in blocking([defect(fixing="new-fix")])] == ["D-01"]


AREAS = Areas(
    {"src/**": ["add"], "docs/**": []}, {"task-list": ["list"]}, ["smoke"], {"add": ["upgrade"]}
)


def test_scenarios_need_an_origin_and_known_tags_and_every_area_needs_a_scenario() -> None:
    ok = [
        scenario("QA-001", None, True, "smoke", "add"),
        scenario("QA-002", None, True, "list", "upgrade"),
    ]
    assert check_scenarios(ok, AREAS) == []
    assert any(
        "origin" in p for p in check_scenarios([scenario("QA-003", None, False, "smoke")], AREAS)
    )
    assert any(
        "'bogus'" in p for p in check_scenarios([scenario("QA-004", None, True, "bogus")], AREAS)
    )
    assert any("area 'list' has no scenario" in p for p in check_scenarios(ok[:1], AREAS))


def test_run_log_headings_must_have_the_agreed_shape_and_increase() -> None:
    first = "## R-01 2026-11-26 | trigger: add-qa-engineer | commit: abc1234\n- ran 3\n"
    second = "## R-02 2026-11-27 | trigger: x | commit: working-tree\n"
    assert check_log(first + second) == []
    assert any("bad run heading" in p for p in check_log("## Run one\n"))
    again = "## R-02 2026-11-28 | trigger: y | commit: z\n"
    assert any("increase" in p for p in check_log(first + second + again))
    assert check_log("# Run log\n\nNothing yet.\n") == []


# --- the real files -------------------------------------------------------------------


def archived_changes() -> list[str]:
    """The archived changes."""
    archive = ROOT / "openspec" / "changes" / "archive"
    return [p.name for p in archive.iterdir() if p.is_dir()] if archive.is_dir() else []


def changes_in_progress() -> list[str]:
    """The changes not yet archived: a fix is recorded before its archive."""
    changes = ROOT / "openspec" / "changes"
    return [p.name for p in changes.iterdir() if p.is_dir() and p.name != "archive"]


def open_backlog_items() -> dict[str, str]:
    """Each open backlog item's ID and its whole block of text."""
    text = (ROOT / "BACKLOG.md").read_text(encoding="utf-8")
    open_part = text.split("## Open", 1)[1].split("## Done", 1)[0]
    blocks = re.split(r"^(?=### B-\d+ )", open_part, flags=re.MULTILINE)
    return {m[1]: block for block in blocks if (m := re.match(r"### (B-\d+) ", block))}


@pytest.mark.parametrize("name", ["README.md", "charters.md", "areas.json", "DEFECTS.md", "LOG.md"])
def test_the_qa_files_exist(name: str) -> None:
    assert (QA / name).is_file(), f"qa/{name} is missing"


def test_the_real_scenarios_and_areas_are_consistent() -> None:
    scenarios = load_scenarios(QA)
    assert scenarios, "qa/scenarios has no scenario yet"
    assert check_scenarios(scenarios, Areas.load(QA / "areas.json")) == []


def test_the_real_slow_set_has_no_problems() -> None:
    """Boundary guard: passes today."""
    assert slow_set_problems(load_scenarios(QA), Areas.load(QA / "areas.json")) == []


def test_the_real_defect_log_is_consistent() -> None:
    defects = parse_defects((QA / "DEFECTS.md").read_text(encoding="utf-8"))
    problems = check_defects(
        defects,
        load_scenarios(QA),
        archived_changes(),
        open_backlog_items(),
        in_progress=changes_in_progress(),
    )
    assert problems == []


def spec_capabilities() -> list[str]:
    """The capability folders of the specs and of every change in progress (not ``archive``)."""
    folders = [ROOT / "openspec" / "specs"]
    changes = ROOT / "openspec" / "changes"
    folders += [p / "specs" for p in changes.iterdir() if p.is_dir() and p.name != "archive"]
    return sorted(
        {p.name for folder in folders if folder.is_dir() for p in folder.iterdir() if p.is_dir()}
    )


def test_every_tracked_file_is_covered_by_areas_json() -> None:
    areas = Areas.load(QA / "areas.json")
    uncovered = [
        path
        for path in tracked_files()
        if any("is not in areas.json" in reason for reason in select([path], [], areas).reasons)
    ]
    assert not uncovered, "not covered by qa/areas.json:\n" + "\n".join(uncovered)


def test_every_spec_capability_has_an_entry_in_areas_json() -> None:
    areas = Areas.load(QA / "areas.json")
    capabilities = spec_capabilities()
    assert capabilities, "openspec/specs has no capability"
    assert [name for name in capabilities if name not in areas.capabilities] == []


def test_a_path_that_no_rule_covers_is_reported_by_the_coverage_check() -> None:
    areas = Areas({"src/**": ["add"]}, {}, ["smoke"], {})
    reasons = select(["PLAN.md"], [], areas).reasons
    assert any("PLAN.md is not in areas.json" in reason for reason in reasons)


def test_the_real_run_log_is_consistent() -> None:
    assert check_log((QA / "LOG.md").read_text(encoding="utf-8")) == []


FILE_SCENARIO = "## {id} Title [x]\n$ tq list\n"


def test_a_scenario_id_in_two_files_is_refused_naming_both(tmp_path: Path) -> None:
    folder = tmp_path / "scenarios"
    folder.mkdir()
    (folder / "a.md").write_text(FILE_SCENARIO.format(id="QA-001"), encoding="utf-8")
    (folder / "b.md").write_text(FILE_SCENARIO.format(id="QA-001"), encoding="utf-8")
    with pytest.raises(ScenarioError, match=r"b\.md:1: duplicate scenario ID QA-001 .*a\.md"):
        load_scenarios(tmp_path)


def test_scenarios_of_several_files_load_in_file_name_order(tmp_path: Path) -> None:
    folder = tmp_path / "scenarios"
    folder.mkdir()
    # Written in reverse, and enough of them that directory order is unlikely to be sorted.
    for number in range(9, 0, -1):
        (folder / f"{number}.md").write_text(
            FILE_SCENARIO.format(id=f"QA-00{number}"), encoding="utf-8"
        )
    assert [scenario.id for scenario in load_scenarios(tmp_path)] == [
        f"QA-00{n}" for n in range(1, 10)
    ]


def test_install_tq_runs_uv_tool_install_in_the_repo_with_private_tool_folders(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bin_dir = tmp_path / "fakebin"
    bin_dir.mkdir()
    record = tmp_path / "record.json"
    fake = bin_dir / "uv"
    fake.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys\n"
        "from pathlib import Path\n"
        f"json.dump({{'args': sys.argv[1:], 'cwd': os.getcwd(),\n"
        "  'tool_dir': os.environ.get('UV_TOOL_DIR'),\n"
        "  'bin_dir': os.environ.get('UV_TOOL_BIN_DIR')},\n"
        f"  open({str(record)!r}, 'w'))\n"
        # The installed tool has its one site-packages folder, where the clock shim goes.
        "tools = Path(os.environ['UV_TOOL_DIR'])\n"
        "site = tools / 'tq' / 'lib' / 'python3.12' / 'site-packages'\n"
        "(site / 'tq').mkdir(parents=True)\n"
        # The installed package's configuration, whose lock wait install_tq shortens.
        "(site / 'tq' / 'config.toml').write_text('busy_timeout_seconds = 5\\n')\n",
        encoding="utf-8",
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    repo = tmp_path / "repo"
    repo.mkdir()
    root = tmp_path / "root"
    result = install_tq(repo, root)
    assert result == root / "bin" / "tq"
    seen = json.loads(record.read_text(encoding="utf-8"))
    assert seen == {
        "args": ["tool", "install", "--quiet", "--force", "."],
        "cwd": str(repo),
        "tool_dir": str(root / "tools"),
        "bin_dir": str(root / "bin"),
    }


def test_install_tq_fails_when_uv_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bin_dir = tmp_path / "fakebin"
    bin_dir.mkdir()
    fake = bin_dir / "uv"
    fake.write_text(f"#!{sys.executable}\nimport sys\nsys.exit(5)\n", encoding="utf-8")
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    with pytest.raises(subprocess.CalledProcessError) as caught:
        install_tq(tmp_path, tmp_path / "root")
    assert caught.value.returncode == 5


# --- the shortened busy timeout (ADR-32) ------------------------------------------------------

SHIPPED_CONFIG = ROOT / "src" / "tq" / "config.toml"
SHORT_LINE = "busy_timeout_seconds = 2  # shortened by the QA runner (qa/README.md)"
CONFIG_UV = """\
#!{python}
import os
from pathlib import Path

folder = Path(os.environ["UV_TOOL_DIR"]) / "tq" / "lib" / "python3.12" / "site-packages"
(folder / "tq").mkdir(parents=True)
(folder / "tq" / "config.toml").write_text(
    "busy_timeout_seconds = 5        # how long to wait\\n"
    "reminder_busy_timeout_seconds = 0.2   # reminder\\n"
)
"""


def site_with_config(tmp_path: Path, text: str | None) -> Path:
    site = tmp_path / "site"
    (site / "tq").mkdir(parents=True)
    if text is not None:
        (site / "tq" / "config.toml").write_text(text, encoding="utf-8")
    return site


def test_every_scenario_that_waits_for_the_busy_line_locks_longer_than_the_qa_timeout() -> None:
    locks = [
        command.lock_seconds
        for scenario in load_scenarios(QA)
        for command in scenario.commands
        if command.lock_seconds is not None
        and any("is busy" in line for line in command.expected_err)
    ]
    assert locks
    assert [seconds for seconds in locks if seconds <= QA_BUSY_TIMEOUT_SECONDS] == []


def test_the_qa_readme_names_the_qa_busy_timeout() -> None:
    text = (QA / "README.md").read_text(encoding="utf-8")
    assert f"busy_timeout_seconds = {QA_BUSY_TIMEOUT_SECONDS}" in text


def test_shorten_busy_timeout_rewrites_only_the_busy_line_of_the_shipped_config(
    tmp_path: Path,
) -> None:
    original = SHIPPED_CONFIG.read_text(encoding="utf-8")
    site = site_with_config(tmp_path, original)
    shorten_busy_timeout(site)
    got = (site / "tq" / "config.toml").read_text(encoding="utf-8").splitlines(keepends=True)
    before = original.splitlines(keepends=True)
    assert len(got) == len(before)
    changed = [(a, b) for a, b in zip(before, got, strict=True) if a != b]
    assert len(changed) == 1
    assert changed[0][0].startswith("busy_timeout_seconds")
    assert changed[0][1] == SHORT_LINE + "\n"
    assert any(line.startswith("reminder_busy_timeout_seconds = 0.2") for line in got)


@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("a = 1\nreminder_busy_timeout_seconds = 0.2\n", 0),
        ("busy_timeout_seconds = 5\nbusy_timeout_seconds = 6\n", 2),
    ],
)
def test_shorten_busy_timeout_refuses_zero_or_two_busy_lines(
    tmp_path: Path, text: str, found: int
) -> None:
    site = site_with_config(tmp_path, text)
    config = site / "tq" / "config.toml"
    message = f"{config}: expected one busy_timeout_seconds line, found {found}"
    with pytest.raises(SandboxError, match=re.escape(message)):
        shorten_busy_timeout(site)


def test_shorten_busy_timeout_refuses_a_missing_file(tmp_path: Path) -> None:
    site = site_with_config(tmp_path, None)
    message = f"{site / 'tq' / 'config.toml'} does not exist"
    with pytest.raises(SandboxError, match=re.escape(message)):
        shorten_busy_timeout(site)


def test_install_tq_shortens_the_busy_timeout_of_the_installed_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bin_dir = tmp_path / "fakebin"
    bin_dir.mkdir()
    fake_command(bin_dir / "uv", CONFIG_UV)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    root = tmp_path / "root"
    install_tq(tmp_path, root)
    config = root / "tools" / "tq" / "lib" / "python3.12" / "site-packages" / "tq" / "config.toml"
    lines = config.read_text(encoding="utf-8").splitlines()
    assert SHORT_LINE in lines
    assert "reminder_busy_timeout_seconds = 0.2   # reminder" in lines
