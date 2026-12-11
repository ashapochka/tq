"""Check that every spec scenario has a Gherkin scenario of the same name.

The scenarios in an OpenSpec spec are the contract. This script fails (exit
status 1) and lists the names that have no executable counterpart in
``tests/product/features/``, so the specs and the tests cannot drift apart.

By default it checks:

* every spec under ``openspec/specs/`` (the main specs, the current contract), and
* every in-progress change under ``openspec/changes/`` that has at least one
  task ticked off (a change whose work has not started has no tests yet).

A scenario of a main spec (``openspec/specs/``) is not checked when its requirement is listed
under ``## REMOVED Requirements`` in the delta spec of the same capability in a
checked change: the change deletes it at archive, so its test may go first.

Use ``--all`` to check every change, or ``--change NAME`` to check one.
Archived changes (``openspec/changes/archive/``) are never checked.

Usage:
    uv run python scripts/check_traceability.py [--root DIR] [--all | --change NAME]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SPEC_SCENARIO = re.compile(r"^####\s+Scenario:\s*(.+?)\s*$")
GHERKIN_SCENARIO = re.compile(r"^\s*Scenario(?: Outline)?:\s*(.+?)\s*$")
REQUIREMENT = re.compile(r"^###\s+Requirement:\s*(.+?)\s*$")
SECTION = re.compile(r"^##\s+(.+?)\s*$")
CHECKED_TASK = re.compile(r"^- \[[xX]\]", re.MULTILINE)


def scenario_names(path: Path, pattern: re.Pattern[str]) -> list[str]:
    """Return the scenario names found in one file, in file order."""
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match:
            names.append(match.group(1))
    return names


def removed_requirements(delta: Path) -> set[str]:
    """Return the requirement names a delta spec lists under REMOVED Requirements."""
    names: set[str] = set()
    in_removed = False
    for line in delta.read_text(encoding="utf-8").splitlines():
        section = SECTION.match(line)
        if section:
            in_removed = section.group(1) == "REMOVED Requirements"
            continue
        requirement = REQUIREMENT.match(line)
        if in_removed and requirement:
            names.add(requirement.group(1))
    return names


def removed_in_changes(checked: list[Path], spec: Path) -> set[str]:
    """Return the requirements of a main spec that a checked change removes."""
    capability = spec.parent.name
    names: set[str] = set()
    for change_dir in checked:
        delta = change_dir / "specs" / capability / "spec.md"
        if delta.is_file():
            names.update(removed_requirements(delta))
    return names


def scenarios_by_requirement(path: Path) -> list[tuple[str, str]]:
    """Return ``(requirement, scenario name)`` pairs of a spec, in file order."""
    pairs = []
    requirement = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        heading = REQUIREMENT.match(line)
        if heading:
            requirement = heading.group(1)
        scenario = SPEC_SCENARIO.match(line)
        if scenario:
            pairs.append((requirement, scenario.group(1)))
    return pairs


def has_started(change_dir: Path) -> bool:
    """Tell whether a change has at least one task ticked off."""
    tasks = change_dir / "tasks.md"
    return tasks.is_file() and bool(CHECKED_TASK.search(tasks.read_text(encoding="utf-8")))


def spec_files(root: Path, only_change: str | None, check_all: bool) -> list[Path]:
    """Choose the spec files whose scenarios must have tests."""
    openspec = root / "openspec"
    if only_change:
        return sorted((openspec / "changes" / only_change).glob("specs/**/spec.md"))
    files = sorted((openspec / "specs").glob("**/spec.md"))
    for change_dir in checked_changes(openspec / "changes", check_all):
        files.extend(sorted(change_dir.glob("specs/**/spec.md")))
    return files


def live_changes(changes: Path) -> list[Path]:
    """List the change folders that are not archived."""
    if not changes.is_dir():
        return []
    return sorted(p for p in changes.iterdir() if p.is_dir() and p.name != "archive")


def checked_changes(changes: Path, check_all: bool) -> list[Path]:
    """List the live changes whose specs are checked: all, or those that have started."""
    return [p for p in live_changes(changes) if check_all or has_started(p)]


def find_missing(root: Path, only_change: str | None = None, check_all: bool = False) -> list[str]:
    """Return ``spec path: scenario name`` for each scenario without a Gherkin twin."""
    features: set[str] = set()
    for feature in (root / "tests" / "product" / "features").glob("**/*.feature"):
        features.update(scenario_names(feature, GHERKIN_SCENARIO))
    missing = []
    main_specs = root / "openspec" / "specs"
    checked = checked_changes(root / "openspec" / "changes", check_all)
    for spec in spec_files(root, only_change, check_all):
        removed = removed_in_changes(checked, spec) if main_specs in spec.parents else set()
        for requirement, name in scenarios_by_requirement(spec):
            if name not in features and requirement not in removed:
                missing.append(f"{spec.relative_to(root)}: {name}")
    return missing


def main(argv: list[str] | None = None) -> int:
    """Run the check and return the process exit status."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true", help="check every change")
    group.add_argument("--change", help="check only this change")
    args = parser.parse_args(argv)

    missing = find_missing(args.root, args.change, args.all)
    if missing:
        print("Spec scenarios without a Gherkin scenario of the same name:", file=sys.stderr)
        for entry in missing:
            print(f"  {entry}", file=sys.stderr)
        return 1
    print("Traceability OK: every checked spec scenario has a Gherkin scenario.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
