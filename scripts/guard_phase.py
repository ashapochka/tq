"""The phase guard: hold a step of the change lifecycle until its phase file is read, and a
gate's step until the phase before it has passed (L-69, ADR-42).

Claude Code runs it as four hooks (``.claude/settings.json``); the mode is the first
command-line argument and the hook input is JSON on standard input:

* ``prompt`` (``UserPromptSubmit``): the user's own words: ``phase-guard off`` and
  ``phase-guard on``, ``apply`` (or ``/deliver <change>``), ``accept``, and the numbers
  that answer a start choice, several of which pick a run (L-73) (``guard_phase_words``).
* ``record`` (``PostToolUse``): what the session read and ran (``guard_phase_record``).
* ``reset`` (``SessionStart`` after a compaction or a resume): the reads are forgotten.
* ``check`` (``PreToolUse``): deny a step whose phase file is unread or whose gate is not
  met (the steps are in ``guard_phase_steps``).

A reminder that cannot be forgotten, not a security boundary. It never answers ``allow``:
a call it does not hold goes through the normal permission flow. Malformed input or a call
it does not hold prints nothing; a state error on a step it holds denies. Standard library
only. A guard script: the Lead's lane.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

import guard_phase_record as state
import guard_phase_steps as steps
import guard_phase_words as user_words

LIFT = "Only the user can lift the guard, by starting a message with 'phase-guard off'."
RESET_CONTEXT = (
    "The context was compacted or resumed: before the next step of a phase, read again "
    "`.claude/skills/change-lifecycle/agents.md` and the file of the phase you are in "
    "(change-lifecycle, Phase files). The phase guard holds a phase's steps until you do."
)
STATE_REASON = (
    "The phase guard's state is the user's, not the Lead's: no call may change it, even with "
    "the guard off (L-69)."
)
SESSION_ID = re.compile(r"[A-Za-z0-9_-]+")
RUN_ACCEPTANCE = "Accepted by the Lead under L-73."  # the last line of a picked run's report


def check(held: list[steps.Step], session: state.State, project: Path) -> str:
    """The denial reason for the first held step that has one, or ``""``; notes when a verify
    task goes through, with the guard off too."""
    reason = ""
    if session.get("off") is not True:
        for step in held:
            reason = _step_reason(step, session, project)
            if reason:
                break
    if not reason and any(step.task == "verify" for step in held):
        session["verify_started"] = time.time()
    return reason


def _step_reason(step: steps.Step, session: state.State, project: Path) -> str:
    """Why one step is held: its phase file is unread (checked first) or its gate not met."""
    reads = session.get("reads")
    if not isinstance(reads, list) or step.phase_file not in reads:
        return (
            f"Read {steps.SKILL_DIR}/{step.phase_file} first: this step belongs to "
            f"{steps.PHASES[step.phase_file]}, and the phase guard holds a phase's steps until "
            f"its file is read in this session, and again after a compaction (L-69). {LIFT}"
        )
    return _gate(step, session, project)


def _gate(step: steps.Step, session: state.State, project: Path) -> str:
    """The denial reason when the step's gate has not passed, or ``""``."""
    if step.gate == "applied":
        entry = state.change_entry(step.change)
        if "g1" in entry and "applied" not in entry:
            return (
                f'BUILD of {step.change} waits for the user\'s "apply" (or /deliver '
                f"{step.change}) to its G1 brief, and the phase guard has none (L-69). {LIFT}"
            )
    if step.gate == "verified" and not _verified(session):
        return (
            "G2 waits for a passing verify task in this session, and the phase guard has none: "
            f"run the verify task (L-69). {LIFT}"
        )
    if step.gate == "accepted" and not _accepted(step.change, session, project):
        return (
            f"CLOSE of {step.change} waits for its acceptance report "
            f'(openspec/changes/{step.change}/acceptance.md) and the user\'s "accept" to it in '
            "this session, or, in a run the user picked in this session, the report's last "
            f'line "{RUN_ACCEPTANCE}", and the phase guard has neither (L-69, L-73). {LIFT}'
        )
    return ""


def _accepted(change: str, session: state.State, project: Path) -> bool:
    """True when the change's acceptance report exists and the user accepted it, or, in a
    run the user picked (L-73), the report's last line is the Lead's acceptance."""
    report = project / "openspec" / "changes" / change / "acceptance.md"
    if not report.is_file():
        return False
    if session.get("accepted") == change:
        return True
    if session.get("run") is not True:
        return False
    text = report.read_text(encoding="utf-8", errors="replace")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[-1:] == [RUN_ACCEPTANCE]


def _verified(session: state.State) -> bool:
    """True when the session's verify task wrote its review diff after it started."""
    out, started = session.get("verify_out"), session.get("verify_started")
    if not isinstance(out, str) or not isinstance(started, (int, float)):
        return False
    diff = Path(out) / "review.diff"
    return diff.is_file() and diff.stat().st_mtime >= started


def run(mode: str, payload: state.State, project: Path) -> state.State | None:
    """Run one mode; return the hook answer to print, or None."""
    session_id = payload.get("session_id")
    tool_input = payload.get("tool_input")
    tool_input = tool_input if isinstance(tool_input, dict) else {}
    if not isinstance(session_id, str) or not SESSION_ID.fullmatch(session_id):
        return None
    path = state.state_folder() / f"session-{session_id}.json"
    if mode == "check":
        return _deny(_check_reason(str(payload.get("tool_name", "")), tool_input, path, project))
    if mode not in ("record", "reset", "prompt"):
        return None
    with state.locked(), state.changing(path) as session:
        if mode == "record":
            state.record(payload, tool_input, session, project)
        elif mode == "prompt" and isinstance(payload.get("prompt"), str):
            user_words.prompt(str(payload["prompt"]), session)
        elif mode == "reset":
            session["reads"] = []
    if mode != "reset":
        return None
    return {
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": RESET_CONTEXT}
    }


def _check_reason(tool: str, tool_input: state.State, path: Path, project: Path) -> str:
    """The check mode's reason. The state rule comes first, before the state is read; a call
    that takes no step never reads the state; a state error denies a step the guard holds."""
    if steps.names_state(tool, tool_input):
        return STATE_REASON
    held = steps.steps_of(tool, tool_input, project)
    if not held:
        return ""
    try:
        with state.locked(), state.changing(path) as session:
            return check(held, session, project)
    except state.StateError as error:
        return (
            f"The phase guard cannot read its state ({error}), so it holds this step (L-69). {LIFT}"
        )


def _deny(reason: str) -> state.State | None:
    if not reason:
        return None
    answer = {"hookEventName": "PreToolUse", "permissionDecision": "deny"}
    return {"hookSpecificOutput": {**answer, "permissionDecisionReason": reason}}


def main(argv: list[str]) -> int:
    """Read the hook input, print the answer if there is one, and exit 0."""
    mode = argv[1] if len(argv) > 1 else ""
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[1])
    try:
        payload = json.loads(sys.stdin.read())
        answer = run(mode, payload, project) if isinstance(payload, dict) else None
    except (ValueError, state.StateError):  # fails open: a broken guard must not stop all work
        answer = None
    if answer is not None:
        print(json.dumps(answer))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
