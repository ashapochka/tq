"""Run the QA scenarios against the installed ``tq``, each in its own sandbox.

Usage:
    uv run python scripts/qa_run.py [--all | --since REV | --pack [REV] | --slow | --ids QA-001]
    uv run python scripts/qa_run.py --explore qa/scratch/try.md
    uv run python scripts/qa_run.py --list
    uv run python scripts/qa_run.py --check-defects
    uv run python scripts/qa_run.py --log-heading TRIGGER
    uv run python scripts/qa_run.py --check-log

``--since REV`` (the default, with ``HEAD``) runs the scenarios that cover the files
changed since REV, plus the smoke set; it prints what it chose and why. ``--pack [REV]``
runs every scenario outside the slow set (the ones that wait on the real clock), and the
slow set if the files changed since REV select it; ``--slow`` runs only the slow set. The
exit status is 1 if a scenario fails or a known defect turns out to be fixed, and 2 for a
usage error or a scenario the slow set's rules refuse.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

import core_path  # noqa: F401 -- puts the team core on sys.path (ADR-39)
from qa_lib.defects import blocking, parse_defects
from qa_lib.explore import explore
from qa_lib.files import install_tq, load_scenarios
from qa_lib.locations import SandboxError
from qa_lib.model import Scenario, ScenarioError
from qa_lib.run_log import RunLogError, add_heading, check_log, read_log
from qa_lib.runner import run_scenarios, summarize
from qa_lib.selection import (
    Areas,
    SelectionError,
    git_changed_paths,
    select,
    select_pack,
)
from qa_lib.slow_set import slow_set, slow_set_problems
from qa_lib.transcript import parse_scenarios

REPO = Path(__file__).resolve().parents[1]
TIMEOUT = 60.0


def main(argv: list[str]) -> int:
    """Parse the arguments and run the requested mode; return the exit status."""
    parser = argparse.ArgumentParser(description="Run the QA scenarios in sandboxes.")
    parser.add_argument("--qa-dir", type=Path, default=REPO / "qa")
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--tq", type=Path, help="test this executable instead of installing one")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--all", action="store_true", help="run every scenario")
    modes.add_argument("--since", default=None, help="run what covers files changed since REV")
    modes.add_argument(
        "--pack",
        nargs="?",
        const="HEAD",
        metavar="REV",
        help="run every scenario but the slow set, "
        "and the slow set if the files changed since REV select it",
    )
    modes.add_argument(
        "--slow",
        action="store_true",
        help="run only the slow set: the scenarios that wait on the real clock",
    )
    modes.add_argument("--ids", help="comma-separated scenario IDs")
    modes.add_argument("--explore", type=Path, help="run a scratch scenario and show the results")
    modes.add_argument("--check-defects", action="store_true", help="fail on open crash defects")
    modes.add_argument("--list", action="store_true", help="list every scenario and its file")
    modes.add_argument("--log-heading", metavar="TRIGGER", help="append the next run-log heading")
    modes.add_argument("--check-log", action="store_true", help="check the run log's headings")
    args = parser.parse_args(argv)
    try:
        if args.log_heading is not None or args.check_log:
            return _run_log(args)
        if args.check_defects:
            return _check_defects(args.qa_dir)
        if args.list:
            return _list(args.qa_dir)
        return _run(args)
    except (ScenarioError, SandboxError, SelectionError, RunLogError) as error:
        print(f"qa_run: {error}", file=sys.stderr)
        return 2


def _run_log(args: argparse.Namespace) -> int:
    """Append the next heading to the run log, or check the log; install nothing."""
    log = args.qa_dir / "LOG.md"
    if args.check_log:
        problems = check_log(read_log(log))
        print("\n".join(problems) if problems else "run log: ok")
        return 1 if problems else 0
    print(add_heading(log, args.repo, date.today().isoformat(), args.log_heading))
    return 0


def _check_defects(qa_dir: Path) -> int:
    """List open defects and fail if a crash defect is open and not deferred."""
    defects = [
        d for d in parse_defects((qa_dir / "DEFECTS.md").read_text("utf-8")) if d.status == "open"
    ]
    stop = {d.id for d in blocking(defects)}
    for defect in defects:
        note = "BLOCKS" if defect.id in stop else f"deferred: {defect.fields.get('deferred', '-')}"
        print(f"{defect.id} [{defect.severity or '?'}] {defect.title} ({note})")
    print(f"{len(defects)} open, {len(stop)} blocking")
    return 1 if stop else 0


def _list(qa_dir: Path) -> int:
    """Print one line per scenario and a count; install nothing."""
    scenarios = load_scenarios(qa_dir)
    for scenario in scenarios:
        tags = ", ".join(scenario.tags)
        print(f"{scenario.source}: {scenario.id} {scenario.title} [{tags}]")
    files = len({scenario.source for scenario in scenarios})
    print(f"{len(scenarios)} scenarios in {files} files")
    return 0


def _explore(args: argparse.Namespace) -> int:
    """Run a scratch file's scenarios unjudged; read the file first, so a bad one is quick."""
    explored = parse_scenarios(args.explore.read_text("utf-8"), args.explore.name)
    if not explored:
        print(
            f"qa_run: no scenarios found in {args.explore}; a scenario starts with "
            'a heading such as "## QA-900 Title [tag]"',
            file=sys.stderr,
        )
        return 2
    with tempfile.TemporaryDirectory(prefix="qa-run-") as temp:
        work = Path(temp)
        tq = args.tq or install_tq(args.repo, work / "install")
        for scenario in explored:
            print("\n".join(explore(scenario, tq, work / "sandboxes", TIMEOUT)))
    return 0


def _run(args: argparse.Namespace) -> int:
    if args.explore:
        return _explore(args)
    scenarios = load_scenarios(args.qa_dir)
    areas = Areas.load(args.qa_dir / "areas.json")
    problems = slow_set_problems(scenarios, areas)
    if problems:
        print("\n".join(f"qa_run: {problem}" for problem in problems), file=sys.stderr)
        return 2
    chosen = _choose(args, scenarios, areas)  # before the install: a bad revision fails fast
    if chosen is None:
        return 2
    with tempfile.TemporaryDirectory(prefix="qa-run-") as temp:
        work = Path(temp)
        tq = args.tq or install_tq(args.repo, work / "install")
        started = time.monotonic()
        results = run_scenarios(chosen, tq, work / "sandboxes", TIMEOUT)
        seconds = time.monotonic() - started
    text, code = summarize(results, seconds)
    print(text)
    return code


def _choose(
    args: argparse.Namespace, scenarios: list[Scenario], areas: Areas
) -> list[Scenario] | None:
    """The scenarios to run for the chosen mode, or ``None`` after a usage error."""
    if args.all:
        return scenarios
    if args.slow:
        ids = slow_set(scenarios, areas)
        print(
            f"selected {len(ids)} of {len(scenarios)} scenarios: "
            f"the slow set ({', '.join(areas.slow)})"
        )
        return [s for s in scenarios if s.id in ids]
    if args.ids:
        wanted = [name.strip() for name in args.ids.split(",") if name.strip()]
        known = {s.id for s in scenarios}
        missing = [name for name in wanted if name not in known]
        if missing:
            print(f"qa_run: unknown scenario ID(s): {', '.join(missing)}", file=sys.stderr)
            return None
        return [s for s in scenarios if s.id in wanted]
    if args.pack is not None:
        since, mode, choose = args.pack, "for the pack ", select_pack
    else:
        since, mode, choose = args.since or "HEAD", "", select
    selection = choose(git_changed_paths(args.repo, since), scenarios, areas)
    print(f"selected {len(selection.ids)} of {len(scenarios)} scenarios {mode}since {since}:")
    print("\n".join(f"  {reason}" for reason in selection.reasons))
    return [s for s in scenarios if s.id in selection.ids]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
