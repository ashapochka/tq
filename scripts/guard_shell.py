"""Reading a shell command: whether it runs ``tq``, and the rules the agent guards share."""

from __future__ import annotations

import os
import re
import shlex

_PUNCTUATION = set("();<>|&")
_WRAPPERS = {"env", "sudo", "time", "nice", "nohup", "command", "exec", "builtin"}
_ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
# Characters that would make a command more than one plain program call.
SHELL_OPERATORS = set(";&|<>`$\n\r(){}")
_GIT_READ_ONLY = {"diff", "log", "show", "status"}


def is_read_only_git(words: list[str]) -> bool:
    """Whether split command words are a ``git`` command that only reads (no output file)."""
    reads = len(words) > 1 and words[0] == "git" and words[1] in _GIT_READ_ONLY
    return reads and not any(word.startswith("--output") for word in words)


def runs_tq_without_sandbox(command: str) -> bool:
    """Whether a command runs ``tq`` and sets no ``XDG_DATA_HOME`` for it.

    A command that cannot be read (an unbalanced quote) counts as running tq if the
    word appears in it at all, so that the guard asks instead of guessing.
    """
    tokens = _tokens(command)
    if tokens is None:
        return bool(re.search(r"\btq\b", command))
    if any(_sets_data_home(token) for token in tokens):
        return False
    return any(_runs_tq(segment) for segment in _segments(tokens))


def _tokens(command: str) -> list[str] | None:
    """Split a shell command into words and operators, or ``None`` if it cannot be read."""
    text = command.replace("`", " ; ").replace("\n", " ; ")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        return list(lexer)
    except ValueError:
        return None


def _segments(tokens: list[str]) -> list[list[str]]:
    """Split tokens at shell operators into one list of words per simple command."""
    segments: list[list[str]] = [[]]
    for token in tokens:
        if all(char in _PUNCTUATION for char in token):
            segments.append([])
        else:
            segments[-1].append(token)
    return [segment for segment in segments if segment]


def _sets_data_home(token: str) -> bool:
    """Whether a word assigns a non-empty ``XDG_DATA_HOME``."""
    return token.startswith("XDG_DATA_HOME=") and len(token) > len("XDG_DATA_HOME=")


def _runs_tq(segment: list[str]) -> bool:
    """Whether one simple command runs tq: as the command word, or through python."""
    words = _command_words(segment)
    if not words:
        return False
    first = os.path.basename(words[0])
    if first == "tq":
        return True
    is_python = first.startswith("python")
    return is_python and any(
        "tq.cli" in word or (word == "-m" and i + 1 < len(words) and words[i + 1].startswith("tq"))
        for i, word in enumerate(words)
    )


def _command_words(segment: list[str]) -> list[str]:
    """The words of a simple command after assignments, wrappers and ``uv run``."""
    words = list(segment)
    while words:
        word = words[0]
        if _ASSIGNMENT.match(word) or word in _WRAPPERS or word.startswith("-") or word == "uvx":
            words.pop(0)
        elif word == "uv" and len(words) > 1 and words[1] == "run":
            del words[:2]
        else:
            break
    return words
