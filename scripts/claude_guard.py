"""Decide what a Claude Code ``PreToolUse`` hook should answer: ask, allow, deny or rewrite.

Three modes, chosen by the first command-line argument; the hook input is JSON on
standard input and the answer is JSON on standard output (nothing means "no
opinion"):

* ``real-database``: for the Bash tool in every session. Running ``tq`` without a
  data directory of its own would touch the user's real tasks, so the command is
  rewritten to export ``XDG_DATA_HOME`` to a test data home first (``updatedInput``, with
  no permission decision, so the normal permission flow still decides; L-45). A command
  that points ``XDG_DATA_HOME`` at the real data on purpose asks.
* ``qa-bash``: for the QA agent's Bash tool. Only the QA runner and read-only
  ``git`` commands are allowed; everything else is denied.
* ``qa-write``: for the QA agent's Write and Edit tools. Only files under ``qa/``.
* ``test-write``, ``code-write``, ``test-bash`` and ``code-bash``: the maker agents' lanes, decided
  in ``guard_makers`` (ADR-19).

Any failure inside the guard fails safe: ``ask`` for the project hook, ``deny`` for
the agent hooks. Standard library only, so it starts in milliseconds.
"""

from __future__ import annotations

import json
import os
import shlex
import sys
from dataclasses import dataclass
from pathlib import Path

from guard_makers import MAKER_MODES, REASONS, maker_allows
from guard_real_data import ASK_REASON, REAL_HOME_REASON, sandbox_data_home, sandboxed
from guard_search import SEARCH_REASON, is_read_only_search
from guard_shell import (
    SHELL_OPERATORS,
    is_read_only_git,
    points_tq_at_real_data,
    runs_tq,
)

QA_BASH_REASON = (
    "The QA engineer may only run 'uv run python scripts/qa_run.py ...' and read-only "
    "git commands (diff, log, show, status), without shell operators; "
    f"or {SEARCH_REASON}."
)
QA_WRITE_REASON = "The QA engineer may only write files under qa/ in the project."

_RUNNER = ["uv", "run", "python", "scripts/qa_run.py"]


@dataclass(frozen=True)
class Decision:
    """What the hook answers: ``kind`` is allow, ask, deny, none (no opinion), or rewrite
    (run ``updated_input`` instead of the tool input)."""

    kind: str
    reason: str = ""
    updated_input: dict[str, object] | None = None


def decide(mode: str, payload: object, project: Path) -> Decision:
    """Decide for one hook call.

    Args:
        mode: ``real-database``, ``qa-bash``, ``qa-write``, or a maker mode.
        payload: The decoded hook input.
        project: The project directory.

    Returns:
        The decision. An unknown mode or malformed payload fails safe.
    """
    fail_safe = Decision("ask", ASK_REASON) if mode == "real-database" else _deny(mode)
    if not isinstance(payload, dict) or not isinstance(payload.get("tool_input"), dict):
        return fail_safe
    tool_input = payload["tool_input"]
    if mode in MAKER_MODES:
        return (
            Decision("allow", "inside the lane")
            if maker_allows(mode, tool_input, project)
            else fail_safe
        )
    if mode == "real-database":
        return _check_real_database(tool_input)
    if mode == "qa-bash":
        return _check_qa_bash(tool_input.get("command"))
    if mode == "qa-write":
        return _check_qa_write(tool_input.get("file_path"), project)
    return Decision("ask", ASK_REASON)


def _deny(mode: str) -> Decision:
    if mode in MAKER_MODES:
        return Decision("deny", REASONS[mode])
    return Decision("deny", QA_WRITE_REASON if mode == "qa-write" else QA_BASH_REASON)


# --- real database ----------------------------------------------------------------


def _check_real_database(tool_input: dict[str, object]) -> Decision:
    """Ask when the command may point tq at the real data; rewrite any other command that runs
    tq to the test data home (its own data home, set later, still wins); else no opinion."""
    command = tool_input.get("command")
    if not isinstance(command, str):
        return Decision("none")
    if points_tq_at_real_data(command, Path.home()):
        return Decision("ask", REAL_HOME_REASON)
    if runs_tq(command):
        rewritten = {**tool_input, "command": sandboxed(command, sandbox_data_home())}
        return Decision("rewrite", updated_input=rewritten)
    return Decision("none")


# --- the QA agent -----------------------------------------------------------------


def _check_qa_bash(command: object) -> Decision:
    """Allow the QA runner (no ``--tq``, explore files under qa/), read-only git, or one search."""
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
        decision = Decision("ask", ASK_REASON) if mode == "real-database" else _deny(mode)
    answer: dict[str, object] = {"hookEventName": "PreToolUse"}
    if decision.kind == "rewrite":
        answer["updatedInput"] = decision.updated_input
    elif decision.kind != "none":
        answer["permissionDecision"] = decision.kind
        answer["permissionDecisionReason"] = decision.reason
    if decision.kind != "none":
        print(json.dumps({"hookSpecificOutput": answer}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
