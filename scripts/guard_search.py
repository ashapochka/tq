"""Decide whether a maker's or the QA agent's shell command is one read-only search (L-41).

This Claude Code version has no Grep or Glob tool, so a maker searches through Bash. The
maker guard allows one search command that can only read: a listed program, no shell
operator outside single quotes, and no option that acts on files, writes or waits. Double
quotes and backslashes are refused outside single quotes: ``$`` and a backtick expand inside
double quotes, and neither ``'`` in them nor ``\\'`` is a shell quote; a pattern with ``|``,
``(``, ``"`` or ``\\`` must be single-quoted. A guard script: only the Lead edits it.
"""

from __future__ import annotations

import re
import shlex

from guard_shell import SHELL_OPERATORS

SEARCH_COMMANDS = ("grep", "find", "ls", "cat", "head", "tail", "wc")
SEARCH_REASON = (
    "one read-only search (grep, find without -exec, -delete or -fprint, ls, cat, head, "
    "tail without -f, wc), with shell characters only inside single quotes"
)
_SINGLE_QUOTED = re.compile(r"'[^']*'")
# GNU find's actions, then fd's exec options (an `rtk find` may one day run fd; B-199).
_FIND_ACTIONS = frozenset(
    {"-exec", "-execdir", "-ok", "-okdir", "-delete", "-fprint", "-fprint0", "-fprintf", "-fls"}
    | {"-x", "-X", "--exec", "--exec-batch"}
)
# ripgrep's options that run a program (an `rtk grep` may one day run ripgrep; B-199).
_GREP_RUNNERS = ("--pre", "--hostname-bin")


def is_read_only_search(command: object) -> bool:
    """Whether a raw command is one read-only search that cannot act, write or wait."""
    if not isinstance(command, str):
        return False
    outside = _SINGLE_QUOTED.sub("", command)
    if set(outside) & {"'", '"', "\\"} or SHELL_OPERATORS & set(outside):
        return False
    words = shlex.split(command)  # cannot fail: quotes are balanced, no escapes outside them
    if not words or words[0] not in SEARCH_COMMANDS:
        return False
    if words[0] == "find":
        return not _FIND_ACTIONS & set(words)
    if words[0] == "grep":
        return not any(word.startswith(_GREP_RUNNERS) for word in words[1:])
    if words[0] == "tail":
        return not any(_follows(word) for word in words[1:])
    return True


def _follows(word: str) -> bool:
    """Whether a ``tail`` word may ask it to follow the file (any ``--follow`` prefix too)."""
    return word.startswith("-") and bool(set(word) & {"f", "F"})
