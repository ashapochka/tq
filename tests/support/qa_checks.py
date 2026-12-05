"""The checkers of the QA files and of the clock shim's mapping, shared by the tests that run them.

``tests/tooling/unit/test_qa_files.py`` and ``tests/tooling/unit/qa/test_fake_clock.py`` run them
on samples; ``tests/shared/unit/test_qa_files_shared.py`` and
``tests/shared/unit/test_fake_clock_shared.py`` run them on the real files. Nothing here reads a
project file until a test calls a function.
"""

import re
from collections.abc import Mapping
from pathlib import Path

from qa_lib.defects import Defect
from qa_lib.model import Scenario
from qa_lib.selection import Areas, select
from support.clock_reads import clock_reads
from support.commit_hashes import CommitExists, commits_problem, git_commit_exists

SEVERITIES = {"crash", "wrong", "rough"}
STATUSES = {"open", "fixed", "verified", "wontfix"}
REQUIRED = ("severity", "status", "found", "repro", "expected", "actual", "scenario")
LOG_HEADING = re.compile(r"^## (R-\d{2,}) (\d{4}-\d{2}-\d{2}) \| trigger: (.+) \| commit: (\S+)$")
FIRST_ESCAPED_DEFECT = 14
SHORT_LINE = "busy_timeout_seconds = 2  # shortened by the QA runner (qa/README.md)"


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


def site_with_config(tmp_path: Path, text: str | None) -> Path:
    """Make a site-packages folder with a ``tq/config.toml`` holding ``text`` (none: no file)."""
    site = tmp_path / "site"
    (site / "tq").mkdir(parents=True)
    if text is not None:
        (site / "tq" / "config.toml").write_text(text, encoding="utf-8")
    return site


def unmapped_clock_readers(sources: dict[str, str], areas: Areas) -> list[str]:
    """The paths in ``sources`` that read the wall clock and map to no slow area.

    A probe scenario tagged with every slow area is picked by ``select`` only when the
    path maps to one of them (a path no rule covers selects everything, so that counts as
    unmapped).
    """
    probe = [Scenario("QA-900", "probe", list(areas.slow), "t.md", 1)]
    unmapped = []
    for path, source in sources.items():
        if not clock_reads(source):
            continue
        picked = select([path], probe, areas)
        mapped = picked.ids == ["QA-900"] and not any(
            "is not in areas.json" in reason for reason in picked.reasons
        )
        if not mapped:
            unmapped.append(path)
    return unmapped
