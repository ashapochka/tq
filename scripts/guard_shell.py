"""The shell rules the agent guards share: shell operators and read-only ``git``."""

from __future__ import annotations

# Characters that would make a command more than one plain program call.
SHELL_OPERATORS = set(";&|<>`$\n\r(){}")
_GIT_READ_ONLY = {"diff", "log", "ls-files", "show", "status"}


def is_read_only_git(words: list[str]) -> bool:
    """Whether split command words are a ``git`` command that only reads (no output file)."""
    reads = len(words) > 1 and words[0] == "git" and words[1] in _GIT_READ_ONLY
    return reads and not any(word.startswith("--output") for word in words)
