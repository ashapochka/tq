"""The workflow tasks that run the QA pack: ``fixes``, ``qa-start`` and ``qa-end`` (ADR-23, ADR-28).

Moved out of ``flow`` so that it stays within the size limit; ``flow`` imports these.
A check script: in the devops engineer's lane, watched at G2.
"""

from pathlib import Path

from flow_steps import Step, exit_zero, same_as, save_to, show_all

PY = ("uv", "run", "python")
GATES = (*PY, "scripts/run_gates.py")
CHANGED_GATES = (*GATES, "--changed")
QA_RUN = (*PY, "scripts/qa_run.py")
REVIEW_DIFF = (*PY, "scripts/review_diff.py")
GIT_STATE = ("git", "status", "--short", "--", ".", ":!qa")
DEFECT_CHECK = Step("qa defect check", (*QA_RUN, "--check-defects"), show_all)


def qa_pack(since: str) -> Step:
    """The QA pack (ADR-28): a failure is reported, and the task goes on."""
    return Step("qa scripted pass", (*QA_RUN, "--pack", since), exit_zero, stop=False)


def fixes_steps(snapshot: str, out: str, since: str = "HEAD") -> tuple[Step, ...]:
    """After fixes: the gates, the QA pack, the defect check and the diff since the snapshot."""
    return (
        Step("gates", GATES, exit_zero),
        qa_pack(since),
        DEFECT_CHECK,
        Step("review diff since", (*REVIEW_DIFF, "since", snapshot, out), exit_zero),
    )


def qa_start_steps(folder: str, scope: tuple[str, ...], trigger: str) -> tuple[Step, ...]:
    """Save the baseline, write the run log's heading, then run the QA pass over ``scope``."""
    return (
        Step("qa baseline", GIT_STATE, save_to(Path(folder) / "qa-baseline.txt")),
        Step("qa run log heading", (*QA_RUN, "--log-heading", trigger), exit_zero),
        Step("qa scripted pass", (*QA_RUN, *scope), show_all),
    )


def qa_end_steps(folder: str, since: str = "HEAD") -> tuple[Step, ...]:
    """Compare the tree with the baseline, run the QA pack, check the log, then the defects."""
    return (
        Step("qa baseline check", GIT_STATE, same_as(Path(folder) / "qa-baseline.txt")),
        qa_pack(since),
        Step("qa run log check", (*QA_RUN, "--check-log"), exit_zero, stop=False),
        DEFECT_CHECK,
    )
