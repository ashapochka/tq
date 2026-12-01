"""Presentation layer: the commands that change tasks, ``done``, ``undo``, ``rm`` and ``restore``.

Every command handler in this module has the same contract:

Args:
    argv: The words after the command name.
    stdin: Where prompts are answered.
    now: The current moment, timezone-aware.
    settings: The configured command name, default due time and limits.

Returns:
    ``EXIT_OK``, after printing the result to standard output.

Raises:
    TqError: A subclass of it, which ``tq.cli.main`` reports with exit code 1.
    SystemExit: From argparse, on --help or a usage error; ``tq.cli.main`` turns it
        into the exit code.
"""

import argparse
from collections.abc import Callable, Sequence
from datetime import datetime
from typing import TextIO

from tq.cli.exits import EXIT_OK
from tq.cli.parsers import done_parser, restore_parser, rm_parser, undo_parser
from tq.domain.errors import TaskInBinError, TqError
from tq.domain.settings import Settings
from tq.domain.task import Outcome
from tq.render.hints import format_task_in_bin
from tq.render.results import format_done, format_removed, format_restored, format_undone
from tq.service.opening import open_task_service
from tq.service.tasks import TaskService


def done_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``done``: mark the named tasks done and say what happened to each.

    See the module docstring for the Args, Returns and Raises of a handler.
    """

    def complete(service: TaskService, ids: Sequence[int], moment: datetime) -> list[Outcome]:
        return service.changes.complete_tasks(ids, moment)

    parser = done_parser(settings.command)
    try:
        return _change_tasks(parser, argv, now, settings, complete, format_done)
    except TaskInBinError as error:
        raise TqError(format_task_in_bin(settings.command, error.ids)) from error


def undo_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``undo``: put the named done tasks back on the list.

    See the module docstring for the Args, Returns and Raises of a handler.
    """

    def undo(service: TaskService, ids: Sequence[int], moment: datetime) -> list[Outcome]:
        return service.changes.undo_done_tasks(ids)

    parser = undo_parser(settings.command)
    try:
        return _change_tasks(parser, argv, now, settings, undo, format_undone)
    except TaskInBinError as error:
        raise TqError(format_task_in_bin(settings.command, error.ids)) from error


def rm_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``rm``: move the named tasks to the bin and say how to undo it.

    See the module docstring for the Args, Returns and Raises of a handler.
    """

    def remove(service: TaskService, ids: Sequence[int], moment: datetime) -> list[Outcome]:
        return service.changes.remove_tasks(ids, moment)

    def describe(outcome: Outcome) -> str:
        return format_removed(settings.command, outcome)

    parser = rm_parser(settings.command)
    return _change_tasks(parser, argv, now, settings, remove, describe)


def restore_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``restore``: take the named tasks out of the bin.

    See the module docstring for the Args, Returns and Raises of a handler.
    """

    def restore(service: TaskService, ids: Sequence[int], moment: datetime) -> list[Outcome]:
        return service.changes.restore_tasks(ids)

    parser = restore_parser(settings.command)
    return _change_tasks(parser, argv, now, settings, restore, format_restored)


def _change_tasks(
    parser: argparse.ArgumentParser,
    argv: list[str],
    now: datetime,
    settings: Settings,
    action: Callable[[TaskService, Sequence[int], datetime], list[Outcome]],
    describe: Callable[[Outcome], str],
) -> int:
    """Read task IDs, apply ``action`` to them as one all-or-nothing step, print each result."""
    ids = parser.parse_args(argv).ids
    service = open_task_service(settings)
    try:
        outcomes = action(service, ids, now)
    finally:
        service.close()
    for outcome in outcomes:
        print(describe(outcome))
    return EXIT_OK
