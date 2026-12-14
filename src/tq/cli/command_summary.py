"""Command-line layer: reduce a command line to the summary the trace keeps (ADR-48).

The command words and the option words are the command line's own, so this lives in ``cli``.
"""

import re
from collections.abc import Collection, Sequence

from tq.domain.command_summary import CommandSummary
from tq.domain.task_ids import looks_like_task_id, parse_task_id

_INFORMATION_WORDS = ("-h", "--help", "--version")
_OPTION_NAME = re.compile(r"--[A-Za-z][A-Za-z0-9-]*|-[A-Za-z]")


def summarize_command(argv: Sequence[str], command_names: Collection[str]) -> CommandSummary:
    """Reduce the words of a command line to what the trace may keep.

    Args:
        argv: The words after the program name.
        command_names: The names of tq's commands.

    Returns:
        The summary: command, option names, leading task IDs and a count of the other words.
    """
    if not argv:
        return CommandSummary("", (), (), 0)
    first = argv[0]
    if first in command_names or first in _INFORMATION_WORDS:
        command, rest = first, argv[1:]
    elif looks_like_task_id(first):
        command, rest = "id", argv
    else:
        command, rest = "unknown", argv[1:]  # the word may be a title: it is not kept
    ids: list[int] = []
    if command not in ("add", "when"):  # a title or a due time may start with a number
        ids = _leading_ids(rest)
    options = _options(rest[len(ids) :])
    dashes = 1 if "--" in rest[len(ids) :] else 0
    words = len(rest) - len(ids) - len(options) - dashes
    return CommandSummary(command, tuple(options), tuple(ids), words)


def _leading_ids(words: Sequence[str]) -> list[int]:
    """The task IDs at the start of ``words``, up to the first word that is not one."""
    ids: list[int] = []
    for word in words:
        if not looks_like_task_id(word):
            break
        ids.append(parse_task_id(word))
    return ids


def _options(words: Sequence[str]) -> list[str]:
    """The option names in ``words``, cut at ``=``, up to a ``--`` word.

    A dash-digit word (``-50``) is a value and a short dashed word of more letters
    (``-pizza``) may be a title word: neither is an option name.
    """
    options: list[str] = []
    for word in words:
        if word == "--":
            break
        name = word.partition("=")[0]
        if _OPTION_NAME.fullmatch(name):
            options.append(name)
    return options
