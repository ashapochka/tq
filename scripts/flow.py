"""Run the lifecycle's scripted steps as named tasks and print one line per step (ADR-23, B-72).

Usage: ``uv run python scripts/flow.py [--logs DIR] <task> ...``

    red <test-fp-dir> <maker-fp-dir> [--lane code|ops] [--passing ID]... ID...  (or @FILE)
    green <maker-fp-dir> [--lane code|ops] [--save-test TEST-FP-DIR]
    verify <base> <out-dir>
    fixes <snapshot> <out> [--since REV]
    qa-start <dir> [--all | --since REV | --change NAME] [--trigger TEXT]
    qa-end <dir> [--since REV]
    report <change> <base> [--session ID] [--g1 TIME]

Exit 0 when every step is ok, 1 when a step is not, 2 on a usage error.
A check script: in the devops engineer's lane, watched at G2.
"""

import argparse
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

import core_path  # noqa: F401 -- puts the team core on sys.path (ADR-39)
from flow_qa import (
    CHANGED_GATES,
    DEFECT_CHECK,
    GATES,
    PY,
    QA_RUN,
    REVIEW_DIFF,
    fixes_steps,
    qa_end_steps,
    qa_start_steps,
)
from flow_red import red_step
from flow_steps import (
    Runner,
    Step,
    exit_zero,
    first_commit_scope,
    map_watched_paths,
    newest_session,
    report,
    run_steps,
    show_all,
    triggers,
)

# The names moved to flow_qa stay importable from here (re-exports, not the whole API).
__all__ = ["DEFECT_CHECK", "QA_RUN", "fixes_steps", "main", "qa_end_steps", "qa_start_steps"]
FINGERPRINT = (*PY, "scripts/lane_fingerprint.py")
COSTS = (*PY, "scripts/team/agent_costs.py")
UNTRACKED = ("git", "ls-files", "--others", "--exclude-standard")


def _fingerprint(action: str, lane: str, folder: str) -> Step:
    return Step(f"fingerprint {action} {lane}", (*FINGERPRINT, action, lane, folder), exit_zero)


def red_steps(
    test_fp: str, maker_fp: str, ids: Sequence[str], passing: Sequence[str], lane: str = "code"
) -> tuple[Step, ...]:
    """Check the test lane, run the red tests, save the next maker's lane (fingerprint folders)."""
    return (
        _fingerprint("check", "test", test_fp),
        red_step(ids, passing),
        _fingerprint("save", lane, maker_fp),
    )


def green_steps(maker_fp: str, save_test: str | None, lane: str = "code") -> tuple[Step, ...]:
    """Check the maker's lane, run the gates, and optionally save the test lane."""
    steps = (_fingerprint("check", lane, maker_fp), Step("gates", CHANGED_GATES, exit_zero))
    return steps + ((_fingerprint("save", "test", save_test),) if save_test else ())


def verify_steps(base: str, out_dir: str) -> tuple[Step, ...]:
    """Run the full gates, write the review diff and list the architecture candidates."""
    diff = (*REVIEW_DIFF, "full", base, f"{out_dir}/review.diff")
    return (
        Step("gates", GATES, exit_zero),
        Step("review diff", (*diff, f"{out_dir}/review.snap"), exit_zero),
        Step("architecture candidates", (*PY, "scripts/architecture_candidates.py"), triggers),
    )


def report_steps(
    change: str, base: str, session: str, watched: Sequence[str], g1: str | None = None
) -> tuple[Step, ...]:
    """Harvest the ledger, show the costs, KPIs and work records, and list the watched paths."""
    kpis = (*COSTS, "kpis", "--change", change, "--run", session, *(("--g1", g1) if g1 else ()))
    return (
        Step("harvest", (*COSTS, "harvest"), exit_zero),
        Step("change cost", (*COSTS, "report", "--change", change), show_all),
        Step("Lead session cost", (*COSTS, "report", "--run", session), show_all),
        Step("change KPIs", kpis, show_all),
        Step("work records", (*COSTS, "work", "--change", change), show_all),
        Step("watched paths changed", ("git", "diff", "--stat", base, "--", *watched), show_all),
        Step("watched paths new", (*UNTRACKED, "--", *watched), show_all),
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a workflow task and print a summary.")
    parser.add_argument("--logs", help="folder for the steps' full output (default: a new one)")
    tasks = parser.add_subparsers(dest="task", required=True)
    positionals = {  # each task and the arguments it takes before any option
        "red": ("test_fp", "maker_fp"),
        "green": ("maker_fp",),
        "verify": ("base", "out_dir"),
        "fixes": ("snapshot", "out"),
        "qa-start": ("dir",),
        "qa-end": ("dir",),
        "report": ("change", "base"),
    }
    sub = {name: tasks.add_parser(name) for name in positionals}
    # Only red reads arguments from a file (``@FILE``, one argument a line): its id list is long.
    sub["red"].fromfile_prefix_chars = "@"
    for name, arguments in positionals.items():
        for argument in arguments:
            sub[name].add_argument(argument)
    for name in ("red", "green"):
        sub[name].add_argument("--lane", choices=("code", "ops"), default="code")
    sub["red"].add_argument("--passing", action="append", default=[])
    sub["red"].add_argument("ids", nargs="+")
    sub["green"].add_argument("--save-test")
    scope = sub["qa-start"].add_mutually_exclusive_group()
    scope.add_argument("--all", action="store_true")
    scope.add_argument("--since")
    scope.add_argument("--change")
    sub["qa-start"].add_argument("--trigger")
    sub["qa-end"].add_argument("--since", default="HEAD")
    sub["fixes"].add_argument("--since", default="HEAD")
    sub["report"].add_argument("--session")
    sub["report"].add_argument("--g1")
    return parser


def _scope(args: argparse.Namespace, runner: Runner) -> tuple[str, ...]:
    if args.change:
        return first_commit_scope(args.change, runner)
    return ("--all",) if args.all else ("--since", args.since or "HEAD")


def _steps(args: argparse.Namespace, runner: Runner) -> tuple[Step, ...] | None:
    """The task's steps (``verify`` first creates its out-dir); None: ``report`` has no session."""
    if args.task == "red":
        return red_steps(args.test_fp, args.maker_fp, args.ids, args.passing, args.lane)
    if args.task == "green":
        return green_steps(args.maker_fp, args.save_test, args.lane)
    if args.task == "verify":
        Path(args.out_dir).mkdir(parents=True, exist_ok=True)
        return verify_steps(args.base, args.out_dir)
    if args.task == "fixes":
        return fixes_steps(args.snapshot, args.out, args.since)
    if args.task == "qa-start":
        trigger = args.trigger if args.trigger is not None else (args.change or "adhoc")
        return qa_start_steps(args.dir, _scope(args, runner), trigger)
    if args.task == "qa-end":
        return qa_end_steps(args.dir, args.since)
    return _report_steps(args)


def _report_steps(args: argparse.Namespace) -> tuple[Step, ...] | None:
    """The ``report`` steps, or None (with a message) when there is no session or no map key."""
    # Only here: the check tasks (red, green, verify, fixes, qa-*) load only check inputs (ADR-31).
    from team_lib.transcripts import project_dir

    folder = project_dir(Path.cwd(), Path.home())
    session = args.session or newest_session(folder)
    if session is None:
        print(f"flow: no session transcript in {folder}; give --session ID", file=sys.stderr)
        return None
    watched = map_watched_paths()
    if watched is None:
        return None
    return report_steps(args.change, args.base, session, watched, args.g1)


def main(argv: Sequence[str] | None = None, runner: Runner = subprocess.run) -> int:
    """Run the task, print the report, and return the exit status."""
    args = _parser().parse_args(argv)
    if args.task == "red":
        bad = [value for value in (*args.ids, *args.passing) if value != value.strip() or not value]
        if bad:
            print(f"flow: an empty id, or one with spaces at its ends: '{bad[0]}'", file=sys.stderr)
            return 2
    steps = _steps(args, runner)
    if steps is None:
        return 2
    logs = Path(args.logs) if args.logs else Path(tempfile.mkdtemp(prefix="flow-"))
    logs.mkdir(parents=True, exist_ok=True)
    results = run_steps(steps, Path.cwd(), logs, runner)
    print(report(results, logs))
    return 0 if all(result.status == "ok" for result in results) else 1


if __name__ == "__main__":
    sys.exit(main())
