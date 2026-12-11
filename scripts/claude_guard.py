"""Decide what an agent's Claude Code ``PreToolUse`` hook should answer: allow or deny, or ask
for a mode the guard does not know.

The mode is the first command-line argument; the hook input is JSON on standard input
and the answer is JSON on standard output:

* ``qa-bash``: for the QA agent's Bash tool. Only the QA runner and read-only
  ``git`` commands are allowed; everything else is denied.
* ``qa-write``: for the QA agent's Write and Edit tools. Only files under ``qa/``.
* ``test-write``, ``code-write``, ``ops-write``, ``test-bash``, ``code-bash`` and ``ops-bash``:
  the maker agents' lanes, decided in ``guard_makers`` (ADR-19, ADR-31).
* ``draft-write`` and ``draft-bash``: the drafter's lane, decided in ``guard_draft`` (ADR-34).

Any failure inside the guard fails safe: ``deny`` for a known mode, ``ask`` for a mode the
guard does not know (such as the ``real-database`` mode it no longer has, L-47). Standard
library only, so it starts in milliseconds.
"""

from __future__ import annotations

import json
import os
import shlex
import sys
from dataclasses import dataclass
from pathlib import Path

from guard_draft import DRAFT_MODES, DRAFT_REASONS, draft_allows
from guard_makers import MAKER_MODES, REASONS, maker_allows
from guard_search import SEARCH_REASON, is_read_only_search
from guard_shell import SHELL_OPERATORS, is_read_only_git, without_rtk

UNKNOWN_MODE_REASON = (
    "The guard has no mode by this name, so it asks; check the mode the hook's command names."
)
QA_BASH_REASON = (
    "The QA engineer may only run 'uv run python scripts/qa_run.py ...' and read-only "
    "git commands (diff, log, ls-files, show, status), without shell operators; "
    f"or {SEARCH_REASON}."
)
QA_WRITE_REASON = "The QA engineer may only write files under qa/ in the project."

_RUNNER = ["uv", "run", "python", "scripts/qa_run.py"]


@dataclass(frozen=True)
class Decision:
    """What the hook answers: ``kind`` is allow, ask or deny, with the reason shown."""

    kind: str
    reason: str = ""


def decide(mode: str, payload: object, project: Path) -> Decision:
    """Decide for one hook call.

    Args:
        mode: ``qa-bash``, ``qa-write``, or a maker mode.
        payload: The decoded hook input.
        project: The project directory.

    Returns:
        The decision. An unknown mode or malformed payload fails safe.
    """
    fail_safe = _fail_safe(mode)
    if not isinstance(payload, dict) or not isinstance(payload.get("tool_input"), dict):
        return fail_safe
    tool_input = payload["tool_input"]
    if mode == "qa-bash":
        return _check_qa_bash(tool_input.get("command"))
    if mode == "qa-write":
        return _check_qa_write(tool_input.get("file_path"), project)
    if mode in DRAFT_MODES and draft_allows(mode, tool_input, project):
        return Decision("allow", "inside the draft lane")
    if mode in MAKER_MODES and maker_allows(mode, tool_input, project):
        return Decision("allow", "inside the lane")
    return fail_safe  # a maker's step outside its lane is denied; an unknown mode asks


def _fail_safe(mode: str) -> Decision:
    """Deny for a known mode, with its reason; ask for a mode the guard does not know."""
    if mode in DRAFT_MODES:
        return Decision("deny", DRAFT_REASONS[mode])
    if mode in MAKER_MODES:
        return Decision("deny", REASONS[mode])
    if mode == "qa-bash":
        return Decision("deny", QA_BASH_REASON)
    if mode == "qa-write":
        return Decision("deny", QA_WRITE_REASON)
    return Decision("ask", UNKNOWN_MODE_REASON)


# --- the QA agent -----------------------------------------------------------------


def _check_qa_bash(command: object) -> Decision:
    """Allow the QA runner (no ``--tq``, explore files under qa/), read-only git, or one search,
    also with one ``rtk`` or ``rtk bypass`` at its start or right after ``uv run``."""
    command = without_rtk(command)
    if is_read_only_search(command):
        return Decision("allow", "a read-only search")
    if not isinstance(command, str) or SHELL_OPERATORS & set(command):
        return Decision("deny", QA_BASH_REASON)
    try:
        words = shlex.split(command)
    except ValueError:
        return Decision("deny", QA_BASH_REASON)
    if words[:4] == _RUNNER and _runner_args_are_safe(words[4:]):
        return Decision("allow", "the QA runner")
    if is_read_only_git(words):
        return Decision("allow", "read-only git")
    return Decision("deny", QA_BASH_REASON)


def _runner_args_are_safe(args: list[str]) -> bool:
    """No ``--tq`` (it would run any program), and ``--explore`` only on files under qa/."""
    if any(arg == "--tq" or arg.startswith("--tq=") for arg in args):
        return False
    for index, arg in enumerate(args):
        if arg == "--explore":
            target = args[index + 1] if index + 1 < len(args) else ""
            parts = Path(target).parts
            if Path(target).is_absolute() or ".." in parts or not parts or parts[0] != "qa":
                return False
    return True


def _check_qa_write(file_path: object, project: Path) -> Decision:
    """Allow a file only if its real path is inside the project's ``qa/`` folder."""
    deny = Decision("deny", QA_WRITE_REASON)
    if not isinstance(file_path, str) or not Path(file_path).is_absolute():
        return deny
    target = Path(file_path).resolve()
    allowed = (project / "qa").resolve()
    return (
        Decision("allow", "inside qa/")
        if target.is_relative_to(allowed) and target != allowed
        else deny
    )


# --- entry point ------------------------------------------------------------------


def main(argv: list[str]) -> int:
    """Read the hook input, print the answer, and exit 0 (the answer carries the decision)."""
    mode = argv[1] if len(argv) > 1 else ""
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[1])
    try:
        decision = decide(mode, json.loads(sys.stdin.read()), project)
    except Exception:  # fail safe: a broken guard must never silently allow
        decision = _fail_safe(mode)
    answer = {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision.kind,
        "permissionDecisionReason": decision.reason,
    }
    print(json.dumps({"hookSpecificOutput": answer}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
