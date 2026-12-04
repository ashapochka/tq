"""Check that every spec scenario has a Gherkin scenario of the same name.

The scenarios in an OpenSpec spec are the contract. This script fails (exit
status 1) and lists the names that have no executable counterpart in
``tests/product/features/``, so the specs and the tests cannot drift apart.

By default it checks:

* every spec under ``openspec/specs/`` (the archived, current contract), and
* every in-progress change under ``openspec/changes/`` that has at least one
  task ticked off (a change whose work has not started has no tests yet).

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
CHECKED_TASK = re.compile(r"^- \[[xX]\]", re.MULTILINE)


def scenario_names(path: Path, pattern: re.Pattern[str]) -> list[str]:
    """Return the scenario names found in one file, in file order."""
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match:
            names.append(match.group(1))
    return names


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
    for change_dir in live_changes(openspec / "changes"):
        if check_all or has_started(change_dir):
            files.extend(sorted(change_dir.glob("specs/**/spec.md")))
    return files


def live_changes(changes: Path) -> list[Path]:
    """List the change folders that are not archived."""
    if not changes.is_dir():
        return []
    return sorted(p for p in changes.iterdir() if p.is_dir() and p.name != "archive")


def find_missing(root: Path, only_change: str | None = None, check_all: bool = False) -> list[str]:
    """Return ``spec path: scenario name`` for each scenario without a Gherkin twin."""
    features: set[str] = set()
    for feature in (root / "tests" / "product" / "features").glob("**/*.feature"):
        features.update(scenario_names(feature, GHERKIN_SCENARIO))
    missing = []
    for spec in spec_files(root, only_change, check_all):
        for name in scenario_names(spec, SPEC_SCENARIO):
            if name not in features:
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
