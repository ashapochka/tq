"""Reading a shell command: whether it runs ``tq``, and the rules the agent guards share."""

from __future__ import annotations

import os
import re
import shlex

from guard_embedded import WRAPPERS, command_words, split_here_documents, substitutions

_PUNCTUATION = set("();<>|&")
_SHELLS = {"sh", "bash", "dash", "zsh", "ksh"}
_FIND_RUNNERS = {"-exec", "-execdir", "-ok", "-okdir"}
# Characters that would make a command more than one plain program call.
SHELL_OPERATORS = set(";&|<>`$\n\r(){}")
_GIT_READ_ONLY = {"diff", "log", "show", "status"}


def is_read_only_git(words: list[str]) -> bool:
    """Whether split command words are a ``git`` command that only reads (no output file)."""
    reads = len(words) > 1 and words[0] == "git" and words[1] in _GIT_READ_ONLY
    return reads and not any(word.startswith("--output") for word in words)


# For a command that cannot be split: tq as a command word, at a line start or after a shell
# operator, optionally after assignments and with a path prefix (design 4b).
# Wrappers may come before it, each with its options, as in the splittable reading.
_WRAPPER_WORDS = "|".join(sorted({*WRAPPERS, "uvx"})) + r"|uv\s+run"
_SETTINGS = r"(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)*"
_TQ_COMMAND = re.compile(
    r"(?:^|[;&|(`]|\$\()\s*"
    + _SETTINGS
    + rf"(?:(?:{_WRAPPER_WORDS})\s+(?:-\S*\s+)*"
    + _SETTINGS
    + r")*(?:\S*/)?tq(?=\s|$|[;&|)`])",
    re.MULTILINE,
)
_TQ_MODULE = re.compile(r"tq\.cli|-m\s+tq\b")
# In Python code: tq as a word of its own, not part of a path or a longer name.
_TQ_IN_CODE = re.compile(r"(?<![\w/.-])tq(?![\w/-])")


def runs_tq_without_sandbox(command: str) -> bool:
    """Whether a command runs ``tq`` and sets no ``XDG_DATA_HOME`` for it.

    Quoted text and here-documents are data unless the command runs them (design D3): a
    here-document given to a shell is read as commands and one given to Python as code; a
    command substitution (``$(...)`` or backticks, outside single quotes) is read as a
    command; a shell's ``-c``, ``eval``, ``python -c``, ``xargs``, ``timeout`` and
    ``find -exec`` run the text they are given.

    A command that cannot be read (an unbalanced quote) counts as running tq when tq appears
    as a command word on any line, or as ``tq.cli`` or ``-m tq``. A ``tq`` inside a path
    (``src/tq/x.py``) or later in a line does not count: asking for those stopped the user
    on nearly every edit.
    """
    text, shell_bodies, python_bodies = _here_document_bodies(command)
    tokens = _tokens(text)
    if tokens is not None and any(_sets_data_home(token) for token in _without_comments(tokens)):
        return False
    if any(_TQ_IN_CODE.search(code) for code in python_bodies):
        return True
    if any(runs_tq_without_sandbox(inner) for inner in shell_bodies + substitutions(text)):
        return True
    if tokens is None:
        return bool(_TQ_COMMAND.search(text) or _TQ_MODULE.search(text))
    return any(_runs_tq(segment) for segment in _segments(tokens))


def _here_document_bodies(command: str) -> tuple[str, list[str], list[str]]:
    """The command without its here-document bodies, then the text to read as commands (the
    bodies given to a shell, and the command substitutions of unquoted bodies) and the bodies
    given to Python; every other body is data and is dropped."""
    text, bodies = split_here_documents(command)
    runners = [(_runner(line), body) for line, body, _quoted in bodies]
    shell = [body for runner, body in runners if runner == "shell"]
    python = [body for runner, body in runners if runner == "python"]
    # An unquoted marker's body still runs its command substitutions, whoever reads it.
    shell += [
        found
        for _line, body, quoted in bodies
        if not quoted
        for found in substitutions(body, quotes=False)
    ]
    return text, shell, python


def _runner(line: str) -> str:
    """``"shell"`` or ``"python"`` if a command on the line is one, otherwise ``""``.

    A line that cannot be split counts as a shell, so its body is read as commands.
    """
    tokens = _tokens(line)
    if tokens is None:
        return "shell"
    names = [os.path.basename(words[0]) for words in map(command_words, _segments(tokens)) if words]
    if any(name in _SHELLS for name in names):
        return "shell"
    if any(name.startswith("python") for name in names):
        return "python"
    return ""


def _tokens(command: str) -> list[str] | None:
    """Split a shell command into words and operators, or ``None`` if it cannot be read."""
    text = command.replace("`", " ; ").replace("\n", " ; ")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""  # a "#" would hide the rest of the command, newlines included
    try:
        return list(lexer)
    except ValueError:
        return None


def _segments(tokens: list[str]) -> list[list[str]]:
    """Split tokens at shell operators into one list of words per simple command."""
    segments: list[list[str]] = [[]]
    for token in tokens:
        if _is_operator(token):
            segments.append([])
        else:
            segments[-1].append(token)
    return [segment for segment in segments if segment]


def _without_comments(tokens: list[str]) -> list[str]:
    """The tokens without comments: from a word that starts with ``#`` to the next operator."""
    kept: list[str] = []
    in_comment = False
    for token in tokens:
        if _is_operator(token):
            in_comment = False
        elif token.startswith("#"):
            in_comment = True
        if not in_comment:
            kept.append(token)
    return kept


def _is_operator(token: str) -> bool:
    """Whether a token is a shell operator such as ``;``, ``|`` or ``&&``."""
    return all(char in _PUNCTUATION for char in token)


def _sets_data_home(token: str) -> bool:
    """Whether a word assigns a non-empty ``XDG_DATA_HOME``."""
    return token.startswith("XDG_DATA_HOME=") and len(token) > len("XDG_DATA_HOME=")


def _runs_tq(segment: list[str]) -> bool:
    """Whether one simple command runs tq: as the command word, or through a program that
    runs the text it is given (a shell, ``eval``, python, ``find -exec``)."""
    words = command_words(segment)
    if not words:
        return False
    first = os.path.basename(words[0])
    if first == "tq":
        return True
    if first in _SHELLS:
        script = _shell_script(words[1:])
        return script is not None and runs_tq_without_sandbox(script)
    if first == "eval":
        return runs_tq_without_sandbox(" ".join(words[1:]))
    if first == "find":
        return any(
            _runs_tq(words[i + 1 :]) for i, word in enumerate(words) if word in _FIND_RUNNERS
        )
    return first.startswith("python") and _python_runs_tq(words)


def _shell_script(arguments: list[str]) -> str | None:
    """The script a shell is given with ``-c`` (also inside ``-lc``, ``-ec``), if any."""
    for index, word in enumerate(arguments):
        if word.startswith("-") and not word.startswith("--") and "c" in word[1:]:
            return arguments[index + 1] if index + 1 < len(arguments) else None
    return None


def _python_runs_tq(words: list[str]) -> bool:
    """Whether a python command runs tq: ``tq.cli``, ``-m tq``, or ``-c`` code naming tq."""
    for index, word in enumerate(words):
        following = words[index + 1] if index + 1 < len(words) else ""
        if "tq.cli" in word or (word == "-m" and following.startswith("tq")):
            return True
        if word == "-c" and _TQ_IN_CODE.search(following):
            return True
    return False
