"""Advice, warnings and refusals: the sentences that tell the user what to do next.

Pure functions that return strings. Part of the presentation layer (see ``tq.render``).
"""

import shlex
from collections.abc import Sequence

from tq.domain.quoting import escaped, quoted

TITLE_FIRST_HINT = "If the rest is your title, put the title first, or write -- after the due time."
"""The advice ``add`` gives when ``--due`` swallowed title words."""


def format_give_a_time(example: str) -> str:
    """Write the hint that follows "Today at 09:00 has already passed.", ending with ``example``."""
    return f"Give a time, for example: {example}."


def format_dash_title_hint(program: str, word: str) -> str:
    """The line after a usage error for ``add``, for a title word that looks like an option."""
    return (
        f"{program} add: if {quoted(word)} is part of the title, write -- before the title words."
    )


def format_unknown_time_zone(program: str, value: str) -> str:
    """The warning that ``TZ`` names no known time zone, so times are read and shown in UTC."""
    return (
        f"{program}: warning: TZ is {quoted(value)}, which is not a known time zone; "
        "times are read and shown in UTC."
    )


def format_version(program: str, version: str) -> str:
    """The ``--version`` line: the program name and its configured version."""
    return f"{program} {version}"


def format_after_version(program: str, word: str) -> str:
    """The refusal of a word typed after ``--version``."""
    return f"{program}: unexpected {quoted(word)} after --version. Try '{program} --version'."


def format_unknown_command(program: str, word: str) -> str:
    """The refusal of a first word that is no command: an unknown option if it starts with ``-``."""
    kind = "option" if word.startswith("-") else "command"
    return f"{program}: unknown {kind} {quoted(word)}. Try '{program} --help'."


def format_when_hint(program: str) -> str:
    """The line after a usage error for ``when`` with an unknown option."""
    return (
        f"{program} when: give only the words of a due time, "
        f"for example: {program} when tomorrow 9am."
    )


def format_unreadable_configuration(program: str, package: str, error: str) -> str:
    """The one line for a configuration file that cannot be used, ending with a reinstall hint.

    Args:
        program: The name the user ran, which starts the line.
        package: The name of the package to reinstall.
        error: The message of the configuration error.
    """
    return f"{program}: {error}. Reinstall {package}."


def format_task_names(ids: Sequence[int]) -> str:
    """Name tasks for a sentence: ``#1``, ``#1 and #2``, ``#1, #2 and #3``, in the order given."""
    names = [f"#{task_id}" for task_id in ids]
    if len(names) == 1:
        return names[0]
    return f"{', '.join(names[:-1])} and {names[-1]}"


def format_task_in_bin(program: str, ids: Sequence[int]) -> str:
    """The refusal of ``done`` and ``undo`` for tasks in the bin, with the restoring command."""
    if len(ids) == 1:
        return f"Task #{ids[0]} is in the bin; restore it first with: {program} restore {ids[0]}"
    numbers = " ".join(map(str, ids))
    return (
        f"Tasks {format_task_names(ids)} are in the bin; "
        f"restore them first with: {program} restore {numbers}"
    )


def format_task_done(program: str, ids: Sequence[int]) -> str:
    """The refusal of a reschedule for done tasks, with the command that undoes ``done``."""
    if len(ids) == 1:
        return (
            f"Task #{ids[0]} is done; put it back on the list first with: {program} undo {ids[0]}"
        )
    numbers = " ".join(map(str, ids))
    return (
        f"Tasks {format_task_names(ids)} are done; "
        f"put them back on the list first with: {program} undo {numbers}"
    )


def format_due_example(program: str, command_words: Sequence[str], due_words: Sequence[str]) -> str:
    """A command that gives the due words a time, as ``tq 1 --due today 17:00``, shell-quoted."""
    return shlex.join([program, *command_words, "--due", *due_words, "17:00"])


def format_add_example(program: str, title_words: Sequence[str], due_words: Sequence[str]) -> str:
    """An ``add`` command that gives the due words a time: ``tq add review --due today 17:00``.

    The words are quoted for the shell where needed. Title words that start with a dash go
    after ``--``, where ``add`` reads them as title words.
    """
    due = ["--due", *due_words, "17:00"]
    if any(word.startswith("-") for word in title_words):
        return shlex.join([program, "add", *due, "--", *title_words])
    return shlex.join([program, "add", *title_words, *due])


def format_command_first_hint(program: str, command: str, words: Sequence[str]) -> str:
    """The line after the usage error of ``tq 3 done``: the command written the right way.

    Args:
        program: The command name, as the user typed it.
        command: The command word that came after the task IDs.
        words: The other words, in order; each is quoted for the shell (``shlex.join``).

    Returns:
        The hint, with control characters written as escapes.
    """
    written = escaped(shlex.join([program, command, *words]))
    return f"{program}: to run {command} on these tasks, write: {written}"


def format_priority_hint(program: str) -> str:
    """The line after a usage error for ``add`` with a priority written without a space."""
    return f"{program} add: for a priority, write -p high (with a space)."
