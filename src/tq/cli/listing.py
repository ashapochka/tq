"""Presentation layer: the ``list`` command.

The command handler in this module has this contract:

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

from datetime import datetime
from typing import TextIO

from tq.cli.exits import EXIT_OK
from tq.cli.parsers import list_parser
from tq.domain.settings import Settings
from tq.domain.views import View
from tq.render.table import format_task_table
from tq.service.opening import open_task_service


def list_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``list``: print the active tasks, or the done tasks or the bin on request.

    Nothing is changed. See the module docstring for the Args, Returns and Raises.
    """
    args = list_parser(settings.command).parse_args(argv)
    view = View.DONE if args.done else View.BIN if args.bin else View.ACTIVE
    service = open_task_service(settings)
    try:
        tasks = service.list_tasks(view)
    finally:
        service.close()
    for line in format_task_table(tasks, now, view):
        print(line)
    return EXIT_OK
