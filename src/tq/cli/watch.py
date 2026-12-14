"""Presentation layer: the ``watch`` command, which reminds you of tasks as they come due.

``watch`` checks for tasks that have come due and were not reminded yet, prints one line
for each, and with ``--toast`` also shows one Windows notification. Without ``--once`` it
checks again every interval until Ctrl-C. Its texts and parser live here (ADR-25).

The command handler in this module has this contract:

Args:
    argv: The words after the command name.
    stdin: Where prompts are answered (not read by ``watch``).
    now: The current moment, timezone-aware.
    settings: The configured command name, the check interval and the timeouts.

Returns:
    ``EXIT_OK``, also after Ctrl-C.

Raises:
    TqError: Reported by ``tq.cli.main`` with exit code 1; a busy database is not one.
    SystemExit: From argparse, on --help or a usage error.
"""

import sys
import time
from collections.abc import Callable
from datetime import UTC, datetime
from typing import TextIO

from tq.cli.command_parser import CommandParser
from tq.cli.exits import EXIT_OK
from tq.cli.trace_output import trace_failed_check, trace_start, trace_stop
from tq.domain.errors import TqError
from tq.domain.priority import DEFAULT_PRIORITY
from tq.domain.settings import Settings
from tq.domain.task import Task
from tq.render.table import format_due
from tq.service.opening import open_task_service
from tq.service.reminders import claim_reminders, show_desktop_notification
from tq.service.tracing import Tracer


def watch_parser(program: str) -> CommandParser:
    """Build the parser for ``watch``: two options and no words."""
    parser = CommandParser(
        prog=f"{program} watch",
        description=(
            "Remind you of each task once, when its due time comes: "
            "checking until Ctrl-C, or once with --once."
        ),
        allow_abbrev=False,
    )
    parser.add_argument(
        "--once", action="store_true", help="check once and exit; for a shell prompt"
    )
    parser.add_argument(
        "--toast", action="store_true", help="also show a Windows notification (from WSL)"
    )
    return parser


def format_reminder(task: Task, now: datetime) -> str:
    """Write the reminder line of a task that came due: ``due #3  call mom  (Tue 24 Nov 10:00)``.

    A priority other than the default is shown after the title, as ``[high]``.
    """
    assert task.due is not None, "a reminded task has a due time"
    line = f"due #{task.id}  {task.title}"
    if task.priority != DEFAULT_PRIORITY:
        line += f"  [{task.priority.label}]"
    return f"{line}  ({format_due(task.due, now)})"


def format_toast_title(program: str, count: int) -> str:
    """Write the notification's title: ``tq: 1 task due`` or ``tq: 2 tasks due``."""
    noun = "task" if count == 1 else "tasks"
    return f"{program}: {count} {noun} due"


def format_toast_line(task: Task) -> str:
    """Write one line of the notification's text: ``#3  call mom``."""
    return f"#{task.id}  {task.title}"


def format_toast_failure(program: str, reason: str) -> str:
    """Write the line that says a Windows notification could not be shown, and why."""
    return (
        f"{program} watch: could not show a Windows notification ({reason}); "
        "reminders still print here."
    )


def format_watch_start(interval_seconds: float) -> str:
    """Write the line printed when ``watch`` starts, naming the check interval."""
    return f"Watching for due tasks every {interval_seconds:g} seconds. Press Ctrl-C to stop."


def watch_command(
    argv: list[str],
    stdin: TextIO,
    now: datetime,
    settings: Settings,
    tracer: Tracer | None = None,
) -> int:
    """Run ``watch`` with the real clock and sleep; the module docstring has the contract."""
    return run_watch(argv, now, settings, lambda: datetime.now(UTC), time.sleep, tracer)


def run_watch(
    argv: list[str],
    now: datetime,
    settings: Settings,
    clock: Callable[[], datetime],
    sleep: Callable[[float], None],
    tracer: Tracer | None = None,
) -> int:
    """Run ``watch`` with the given clock and sleep, so that tests need not wait.

    Args:
        argv: The words after the command name.
        now: The moment of the first check.
        settings: The configured names, interval and timeouts.
        clock: Gives the moment of every check after the first.
        sleep: Waits for the given number of seconds.
        tracer: Writes the trace lines, or ``None`` for none.

    Returns:
        ``EXIT_OK``: after one check with ``--once``, or after Ctrl-C.

    Raises:
        TqError: The database cannot be used, other than being busy.
    """
    args = watch_parser(settings.command).parse_args(argv)
    try:
        if args.once:
            _check(settings, args.toast, now, False, tracer)
            return EXIT_OK
        return _watch_until_interrupted(args.toast, now, settings, clock, sleep, tracer)
    finally:
        trace_stop(tracer, clock())  # the exit line carries the time watch stopped, however


def _watch_until_interrupted(
    toast: bool,
    now: datetime,
    settings: Settings,
    clock: Callable[[], datetime],
    sleep: Callable[[float], None],
    tracer: Tracer | None,
) -> int:
    """Check every interval until Ctrl-C, which ends with ``EXIT_OK``."""
    failure_shown, moment = False, now
    try:
        # Open once, so watch creates, upgrades or refuses the database like every command.
        service = open_task_service(settings)
        try:
            service.list_tasks()  # reads the tasks, so damage is reported before the start line
        finally:
            service.close()
        print(format_watch_start(settings.watch_interval_seconds), file=sys.stderr)
        trace_start(tracer, settings.command, now)
        while True:
            failure_shown = _check(settings, toast, moment, failure_shown, tracer)
            sleep(settings.watch_interval_seconds)
            moment = clock()
    except KeyboardInterrupt:
        print(file=sys.stderr)  # the shell prompt starts on its own line
        return EXIT_OK


def _check(
    settings: Settings, toast: bool, moment: datetime, failure_shown: bool, tracer: Tracer | None
) -> bool:
    """Make one check: print a line for each task that came due, and notify if asked.

    A busy database or a failed notification gets a ``check`` line in the trace.

    Returns:
        Whether the notification failure line has been printed in this run.
    """
    tasks = claim_reminders(
        settings, moment, lambda error: trace_failed_check(tracer, settings.command, moment, error)
    )
    for task in tasks:
        print(format_reminder(task, moment), flush=True)
    if not (toast and tasks):
        return failure_shown
    title = format_toast_title(settings.command, len(tasks))
    try:
        show_desktop_notification(settings, title, [format_toast_line(task) for task in tasks])
    except TqError as error:  # a DesktopNotificationError, which ``cli`` may not import
        if not failure_shown:
            print(format_toast_failure(settings.command, str(error)), file=sys.stderr)
        trace_failed_check(tracer, settings.command, moment, error)  # its warning comes last
        return True
    return failure_shown
