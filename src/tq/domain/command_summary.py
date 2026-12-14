"""Domain layer: what the command trace keeps of a command line (ADR-48).

Kept apart from ``tq.domain.trace``, which loads ``json``: every command builds a summary,
but only a traced run may pay for the formatter (RK-01).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CommandSummary:
    """What the trace keeps of a command line: never its free words.

    Attributes:
        command: The command name, ``id`` for the task ID form, ``unknown`` or ``""``.
        options: The option names, cut at ``=``, in order.
        ids: The task IDs that come first after the command word.
        words: The count of all other words.
    """

    command: str
    options: tuple[str, ...]
    ids: tuple[int, ...]
    words: int
