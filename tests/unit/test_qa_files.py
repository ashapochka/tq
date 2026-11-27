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
from pathlib import Path

import pytest

from qa_lib.defects import Defect, parse_defects
from qa_lib.files import install_tq, load_scenarios
from qa_lib.selection import Areas
from qa_lib.transcript import Scenario, ScenarioError

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / "qa"
SEVERITIES = {"crash", "wrong", "rough"}
STATUSES = {"open", "fixed", "verified", "wontfix"}
REQUIRED = ("severity", "status", "found", "repro", "expected", "actual", "scenario")
LOG_HEADING = re.compile(r"^## (R-\d{2,}) (\d{4}-\d{2}-\d{2}) \| trigger: (.+) \| commit: (\S+)$")


def check_defects(
    defects: list[Defect],
    scenarios: list[Scenario],
    archived: list[str],
    open_backlog: set[str],
) -> list[str]:
    """List what is wrong with the defect log."""
    by_id = {scenario.id: scenario for scenario in scenarios}
    problems: list[str] = []
    seen: set[str] = set()
    for defect in defects:
        if defect.id in seen:
            problems.append(f"{defect.id}: duplicate ID")
        seen.add(defect.id)
        problems += _defect_problems(defect, by_id, archived, open_backlog)
    return problems


def _defect_problems(
    defect: Defect, scenarios: dict[str, Scenario], archived: list[str], open_backlog: set[str]
) -> list[str]:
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
    problems += _status_problems(defect, archived)
    deferred = defect.fields.get("deferred")
    if deferred and deferred not in open_backlog:
        problems.append(f"{where}: 'deferred' must name an open backlog item, not '{deferred}'")
    return problems


def _status_problems(defect: Defect, archived: list[str]) -> list[str]:
    """A fixed or verified defect names its archived change; a wontfix one says why."""
    problems = []
    if defect.status in ("fixed", "verified"):
        name = defect.fields.get("fixed-in", "")
        if not name or not any(a == name or a.endswith("-" + name) for a in archived):
            problems.append(f"{defect.id}: 'fixed-in' must name an archived change, not '{name}'")
    if defect.status == "wontfix" and not defect.fields.get("reason"):
        problems.append(f"{defect.id}: a wontfix defect needs a 'reason'")
    return problems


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


def problems_of(
    *defects: Defect, known: str | None = "D-01", open_backlog=frozenset()
) -> list[str]:
    return check_defects(
        list(defects), [scenario("QA-001", known)], ["2026-11-25-a-fix"], set(open_backlog)
    )


def test_a_well_formed_open_defect_has_no_problems() -> None:
    assert problems_of(defect()) == []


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
    fixed = defect(status="fixed", **{"fixed-in": "a-fix"})
    assert problems_of(fixed, known=None) == []
    assert any("fixed-in" in p for p in problems_of(defect(status="verified"), known=None))
    assert any(
        "fixed-in" in p
        for p in problems_of(defect(status="fixed", **{"fixed-in": "nope"}), known=None)
    )
    assert any("still carries" in p for p in problems_of(fixed, known="D-01"))


def test_wontfix_needs_a_reason_and_keeps_its_known_tag() -> None:
    assert any("reason" in p for p in problems_of(defect(status="wontfix")))
    assert problems_of(defect(status="wontfix", reason="by design")) == []


def test_deferred_names_an_open_backlog_item() -> None:
    assert any("deferred" in p for p in problems_of(defect(deferred="B-18")))
    assert problems_of(defect(deferred="B-18"), open_backlog={"B-18"}) == []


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
    """Archived changes, plus the changes in progress: a fix is recorded before its archive."""
    changes = ROOT / "openspec" / "changes"
    archive = changes / "archive"
    archived = [p.name for p in archive.iterdir() if p.is_dir()] if archive.is_dir() else []
    active = [p.name for p in changes.iterdir() if p.is_dir() and p.name != "archive"]
    return archived + active


def open_backlog_items() -> set[str]:
    text = (ROOT / "BACKLOG.md").read_text(encoding="utf-8")
    open_part = text.split("## Open", 1)[1].split("## Done", 1)[0]
    return set(re.findall(r"^### (B-\d+) ", open_part, re.MULTILINE))


@pytest.mark.parametrize("name", ["README.md", "charters.md", "areas.json", "DEFECTS.md", "LOG.md"])
def test_the_qa_files_exist(name: str) -> None:
    assert (QA / name).is_file(), f"qa/{name} is missing"


def test_the_real_scenarios_and_areas_are_consistent() -> None:
    scenarios = load_scenarios(QA)
    assert scenarios, "qa/scenarios has no scenario yet"
    assert check_scenarios(scenarios, Areas.load(QA / "areas.json")) == []


def test_the_real_defect_log_is_consistent() -> None:
    defects = parse_defects((QA / "DEFECTS.md").read_text(encoding="utf-8"))
    problems = check_defects(defects, load_scenarios(QA), archived_changes(), open_backlog_items())
    assert problems == []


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
        f"json.dump({{'args': sys.argv[1:], 'cwd': os.getcwd(),\n"
        "  'tool_dir': os.environ.get('UV_TOOL_DIR'),\n"
        "  'bin_dir': os.environ.get('UV_TOOL_BIN_DIR')},\n"
        f"  open({str(record)!r}, 'w'))\n",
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
