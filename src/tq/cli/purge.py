"""Presentation layer: ``purge``, which erases tasks in the bin for good after asking.

``purge_command`` has the contract of the handlers in ``tq.cli.changes``.
"""

import sys
from collections.abc import Sequence
from datetime import datetime
from typing import TextIO

from tq.cli.command_parser import CommandParser
from tq.cli.exits import EXIT_OK
from tq.cli.parsers import task_id_argument
from tq.cli.prompts import ask
from tq.domain.errors import TaskNotInBinError, TqError
from tq.domain.settings import Settings
from tq.domain.task import Task
from tq.domain.views import View
from tq.render.hints import format_task_names
from tq.render.table import NOTHING_IN_BIN, format_task_table
from tq.service.opening import open_task_service

NOTHING_ERASED = "Nothing erased."
"""The error for a declined purge."""

NO_TERMINAL = (
    "Nothing erased: purge asks before it erases, and standard input is not a terminal. "
    "Add --yes to erase without asking."
)
"""The error for a purge without --yes whose standard input is not a terminal."""


def purge_parser(program: str) -> CommandParser:
    """Build the parser for ``purge``: task IDs or --all, and --yes.

    Args:
        program: The command name, as the user typed it.

    Returns:
        The parser.
    """
    parser = CommandParser(
        prog=f"{program} purge",
        allow_abbrev=False,
        description=(
            "Erase tasks in the bin for good: they cannot be restored. Shows them and asks first."
        ),
    )
    parser.add_argument(
        "ids",
        nargs="*",
        type=task_id_argument,
        metavar="ID",
        help="the task IDs, as '3' or '#3' (the second needs quotes in most shells)",
    )
    parser.add_argument("--all", action="store_true", help="erase every task in the bin")
    parser.add_argument("-y", "--yes", action="store_true", help="erase without asking")
    return parser


def format_purge_question(count: int) -> str:
    """The question before erasing: ``Erase 1 task for good? [y/N] `` (``tasks`` for more)."""
    noun = "task" if count == 1 else "tasks"
    return f"Erase {count} {noun} for good? [y/N] "


def format_erased(task: Task) -> str:
    """The line for one erased task: ``erased #3  buy milk``."""
    return f"erased #{task.id}  {task.title}"


def format_task_not_in_bin(program: str, ids: Sequence[int]) -> str:
    """The refusal of ``purge`` for tasks not in the bin, with one ``rm`` command for them all."""
    if len(ids) == 1:
        return f"Task #{ids[0]} is not in the bin; remove it first with: {program} rm {ids[0]}"
    numbers = " ".join(map(str, ids))
    return (
        f"Tasks {format_task_names(ids)} are not in the bin; "
        f"remove them first with: {program} rm {numbers}"
    )


def purge_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``purge``: show the tasks, ask, and erase them for good.

    See ``tq.cli.changes`` for the Args, Returns and Raises of a handler.
    """
    parser = purge_parser(settings.command)
    args = parser.parse_args(argv)
    if args.all and args.ids:
        parser.error("give task IDs or --all, not both")
    if not args.all and not args.ids:
        parser.error("give task IDs, or --all for every task in the bin")
    service = open_task_service(settings)
    try:
        tasks = service.tasks_to_purge(None if args.all else args.ids)
        if not tasks:
            print(NOTHING_IN_BIN)
            return EXIT_OK
        if not args.yes:
            _ask(tasks, stdin, now)
        erased = service.purge_tasks([task.id for task in tasks])
    except TaskNotInBinError as error:
        raise TqError(format_task_not_in_bin(settings.command, error.ids)) from error
    finally:
        service.close()
    for task in erased:
        print(format_erased(task))
    return EXIT_OK


def _ask(tasks: list[Task], stdin: TextIO, now: datetime) -> None:
    """Show the tasks and ask; raise ``TqError`` unless the answer is yes."""
    if not stdin.isatty():
        raise TqError(NO_TERMINAL)
    for line in format_task_table(tasks, now, View.BIN):
        print(line, file=sys.stderr)
    answer = ask(format_purge_question(len(tasks)), stdin)
    if answer.strip().lower() not in ("y", "yes"):
        raise TqError(NOTHING_ERASED)
