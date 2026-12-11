"""The shell rules the agent guards share: shell operators, read-only ``git`` and the
``rtk`` output filter a hook may put in front of a command."""

from __future__ import annotations

import re

# Characters that would make a command more than one plain program call.
SHELL_OPERATORS = set(";&|<>`$\n\r(){}")
_GIT_READ_ONLY = {"diff", "log", "ls-files", "show", "status"}
# One "rtk " or "rtk bypass " at the start, or right after "uv run ": a hook adds it to
# filter the output (B-199), as "rtk git status" or "uv run rtk pytest".
_RTK_PREFIX = re.compile(r"^(uv run +)?rtk +(bypass +)?")


def without_rtk(command: object) -> object:
    """The command without one ``rtk`` or ``rtk bypass`` at its start or right after
    ``uv run``; any other value as it is.

    The guards judge the command that is left, so an ``rtk`` subcommand (``rtk recall``)
    or a second ``rtk`` stays denied as an unknown command.
    """
    if not isinstance(command, str):
        return command
    return _RTK_PREFIX.sub(r"\1", command, count=1)


def is_read_only_git(words: list[str]) -> bool:
    """Whether split command words are a ``git`` command that only reads (no output file)."""
    reads = len(words) > 1 and words[0] == "git" and words[1] in _GIT_READ_ONLY
    return reads and not any(word.startswith("--output") for word in words)
