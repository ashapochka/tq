"""The QA files and the QA scripts together: the checkers run on the real ``qa/`` folder.

The checkers are in ``tests/support/qa_checks.py`` and are tested on samples in
``tests/tooling/unit/test_qa_files.py``; the tests here read ``qa/``, ``openspec/``,
``BACKLOG.md`` and ``src/tq/config.toml`` through ``scripts/qa_lib``.
"""

import re
from pathlib import Path

from qa_lib.defects import parse_defects
from qa_lib.files import QA_BUSY_TIMEOUT_SECONDS, load_scenarios, shorten_busy_timeout
from qa_lib.selection import Areas, select
from qa_lib.slow_set import slow_set_problems
from support.qa_checks import (
    SHORT_LINE,
    check_defects,
    check_log,
    check_scenarios,
    site_with_config,
)
from support.repo_files import tracked_files

ROOT = Path(__file__).resolve().parents[3]
QA = ROOT / "qa"
SHIPPED_CONFIG = ROOT / "src" / "tq" / "config.toml"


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


def spec_capabilities() -> list[str]:
    """The capability folders of the specs and of every change in progress (not ``archive``)."""
    folders = [ROOT / "openspec" / "specs"]
    changes = ROOT / "openspec" / "changes"
    folders += [p / "specs" for p in changes.iterdir() if p.is_dir() and p.name != "archive"]
    return sorted(
        {p.name for folder in folders if folder.is_dir() for p in folder.iterdir() if p.is_dir()}
    )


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


def test_the_real_run_log_is_consistent() -> None:
    assert check_log((QA / "LOG.md").read_text(encoding="utf-8")) == []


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
