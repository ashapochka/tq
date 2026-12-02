"""Run the lifecycle's scripted steps as named tasks and print one line per step (ADR-23, B-72).

Usage: ``uv run python scripts/flow.py [--logs DIR] <task> ...``

    red <test-fp-dir> <code-fp-dir> [--passing ID]... ID...
    green <code-fp-dir> [--save-test TEST-FP-DIR]
    verify <base> <out-dir>
    fixes <snapshot> <out> [--since REV]
    qa-start <dir> [--all | --since REV | --change NAME]
    qa-end <dir> [--since REV]
    report <change> <base> [--session ID]

Exit 0 when every step is ok, 1 when a step is not, 2 on a usage error.
A guard script: only the Lead edits it.
"""

import argparse
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from flow_red import red_step
from flow_steps import (
    Runner,
    Step,
    exit_zero,
    first_commit_scope,
    newest_session,
    report,
    run_steps,
    same_as,
    save_to,
    show_all,
    triggers,
    watched_paths,
)
from team_lib.transcripts import project_dir

PY = ("uv", "run", "python")
FINGERPRINT = (*PY, "scripts/lane_fingerprint.py")
GATES = (*PY, "scripts/run_gates.py")
QA_RUN = (*PY, "scripts/qa_run.py")
COSTS = (*PY, "scripts/agent_costs.py")
REVIEW_DIFF = (*PY, "scripts/review_diff.py")
GIT_STATE = ("git", "status", "--short", "--", ".", ":!qa")
UNTRACKED = ("git", "ls-files", "--others", "--exclude-standard")
DEFECT_CHECK = Step("qa defect check", (*QA_RUN, "--check-defects"), show_all)


def _qa_pack(since: str) -> Step:  # the QA pack (ADR-28): a failure is reported, the task goes on
    return Step("qa scripted pass", (*QA_RUN, "--pack", since), exit_zero, stop=False)


def _fingerprint(action: str, lane: str, folder: str) -> Step:
    return Step(f"fingerprint {action} {lane}", (*FINGERPRINT, action, lane, folder), exit_zero)


def red_steps(
    test_fp: str, code_fp: str, ids: Sequence[str], passing: Sequence[str]
) -> tuple[Step, ...]:
    """Check the test lane, run the red tests, save the code lane (fingerprint folders)."""
    return (
        _fingerprint("check", "test", test_fp),
        red_step(ids, passing),
        _fingerprint("save", "code", code_fp),
    )


def green_steps(code_fp: str, save_test: str | None) -> tuple[Step, ...]:
    """Check the code lane, run the gates, and optionally save the test lane."""
    steps = (_fingerprint("check", "code", code_fp), Step("gates", GATES, exit_zero))
    return steps + ((_fingerprint("save", "test", save_test),) if save_test else ())


def verify_steps(base: str, out_dir: str) -> tuple[Step, ...]:
    """Write the review diff and list the architecture candidates."""
    diff = (*REVIEW_DIFF, "full", base, f"{out_dir}/review.diff")
    return (
        Step("review diff", (*diff, f"{out_dir}/review.snap"), exit_zero),
        Step("architecture candidates", (*PY, "scripts/architecture_candidates.py"), triggers),
    )


def fixes_steps(snapshot: str, out: str, since: str = "HEAD") -> tuple[Step, ...]:
    """After fixes: the gates, the QA pack, the defect check and the diff since the snapshot."""
    return (
        Step("gates", GATES, exit_zero),
        _qa_pack(since),
        DEFECT_CHECK,
        Step("review diff since", (*REVIEW_DIFF, "since", snapshot, out), exit_zero),
    )


def qa_start_steps(folder: str, scope: tuple[str, ...]) -> tuple[Step, ...]:
    """Save the baseline of the working tree, then run the QA pass over ``scope``."""
    return (
        Step("qa baseline", GIT_STATE, save_to(Path(folder) / "qa-baseline.txt")),
        Step("qa scripted pass", (*QA_RUN, *scope), show_all),
    )


def qa_end_steps(folder: str, since: str = "HEAD") -> tuple[Step, ...]:
    """Compare the working tree with the baseline, then run the QA pack and defect check."""
    return (
        Step("qa baseline check", GIT_STATE, same_as(Path(folder) / "qa-baseline.txt")),
        _qa_pack(since),
        DEFECT_CHECK,
    )


def report_steps(change: str, base: str, session: str, watched: Sequence[str]) -> tuple[Step, ...]:
    """Harvest the ledger, show the costs and work records, and list the watched paths."""
    return (
        Step("harvest", (*COSTS, "harvest"), exit_zero),
        Step("change cost", (*COSTS, "report", "--change", change), show_all),
        Step("Lead session cost", (*COSTS, "report", "--run", session), show_all),
        Step("work records", (*COSTS, "work", "--change", change), show_all),
        Step("watched paths changed", ("git", "diff", "--stat", base, "--", *watched), show_all),
        Step("watched paths new", (*UNTRACKED, "--", *watched), show_all),
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a workflow task and print a summary.")
    parser.add_argument("--logs", help="folder for the steps' full output (default: a new one)")
    tasks = parser.add_subparsers(dest="task", required=True)
    positionals = {  # each task and the arguments it takes before any option
        "red": ("test_fp", "code_fp"),
        "green": ("code_fp",),
        "verify": ("base", "out_dir"),
        "fixes": ("snapshot", "out"),
        "qa-start": ("dir",),
        "qa-end": ("dir",),
        "report": ("change", "base"),
    }
    sub = {name: tasks.add_parser(name) for name in positionals}
    for name, arguments in positionals.items():
        for argument in arguments:
            sub[name].add_argument(argument)
    sub["red"].add_argument("--passing", action="append", default=[])
    sub["red"].add_argument("ids", nargs="+")
    sub["green"].add_argument("--save-test")
    scope = sub["qa-start"].add_mutually_exclusive_group()
    scope.add_argument("--all", action="store_true")
    scope.add_argument("--since")
    scope.add_argument("--change")
    sub["qa-end"].add_argument("--since", default="HEAD")
    sub["fixes"].add_argument("--since", default="HEAD")
    sub["report"].add_argument("--session")
    return parser


def _scope(args: argparse.Namespace, runner: Runner) -> tuple[str, ...]:
    if args.change:
        return first_commit_scope(args.change, runner)
    return ("--all",) if args.all else ("--since", args.since or "HEAD")


def _steps(args: argparse.Namespace, runner: Runner) -> tuple[Step, ...] | None:
    """The task's steps (``verify`` first creates its out-dir); None: ``report`` has no session."""
    if args.task == "red":
        return red_steps(args.test_fp, args.code_fp, args.ids, args.passing)
    if args.task == "green":
        return green_steps(args.code_fp, args.save_test)
    if args.task == "verify":
        Path(args.out_dir).mkdir(parents=True, exist_ok=True)
        return verify_steps(args.base, args.out_dir)
    if args.task == "fixes":
        return fixes_steps(args.snapshot, args.out, args.since)
    if args.task == "qa-start":
        return qa_start_steps(args.dir, _scope(args, runner))
    if args.task == "qa-end":
        return qa_end_steps(args.dir, args.since)
    folder = project_dir(Path.cwd(), Path.home())
    session = args.session or newest_session(folder)
    if session is None:
        print(f"flow: no session transcript in {folder}; give --session ID", file=sys.stderr)
        return None
    watched = watched_paths(Path("docs/team/profile.md").read_text(encoding="utf-8"))
    return report_steps(args.change, args.base, session, watched)


def main(argv: Sequence[str] | None = None, runner: Runner = subprocess.run) -> int:
    """Run the task, print the report, and return the exit status."""
    args = _parser().parse_args(argv)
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
