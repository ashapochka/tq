"""Argument parsers of the command line: what each command accepts, and the help text.

Part of the presentation layer (see ``tq.cli``). These functions only describe
and read arguments; running a command is done in ``tq.cli``.
"""

import argparse

from tq import COMMAND_NAME
from tq.domain.due import ACCEPTED_FORMS_HELP
from tq.domain.errors import InvalidTaskIdError
from tq.domain.task_ids import parse_task_id


def split_at_double_dash(argv: list[str]) -> tuple[list[str], list[str]]:
    """Split the arguments at the first ``--``: what is before it, and what is after it.

    Everything after ``--`` is title words, even if it looks like an option.
    """
    if "--" not in argv:
        return argv, []
    index = argv.index("--")
    return argv[:index], argv[index + 1 :]


def top_parser() -> argparse.ArgumentParser:
    """Build the parser that only describes the available commands (for help text)."""
    return argparse.ArgumentParser(
        prog=COMMAND_NAME,
        usage=f"{COMMAND_NAME} <command> [options]",
        description="A minimalist task tracker.",
        epilog=(
            "commands:\n"
            f"  add      add a task (see '{COMMAND_NAME} add --help')\n"
            f"  list     show the active tasks, most urgent first (--done, --bin for the others)\n"
            f"  done     mark tasks done; they leave the list and are kept\n"
            f"  rm       move tasks to the bin; nothing is erased\n"
            f"  restore  take tasks out of the bin\n"
            f"  when     show how a due time would be read, without adding a task"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )


def add_parser() -> argparse.ArgumentParser:
    """Build the parser for the options of ``add``."""
    parser = argparse.ArgumentParser(prog=f"{COMMAND_NAME} add", description="Add a task.")
    parser.add_argument(
        "title",
        nargs="*",
        help="the words of the title; no quotes needed. If left out, you are asked for it",
    )
    parser.add_argument(
        "--due",
        nargs="+",
        metavar="WORD",
        help=(
            f"when the task is due; all following words up to the next option are read: "
            f"{ACCEPTED_FORMS_HELP}. Put the title first, or end the due words with --"
        ),
    )
    parser.add_argument(
        "-p",
        "--priority",
        metavar="LEVEL",
        help="how important: high, medium or low (or h, m, l, or 1, 2, 3); default medium",
    )
    return parser


def when_parser() -> argparse.ArgumentParser:
    """Build the parser for ``when``."""
    parser = argparse.ArgumentParser(
        prog=f"{COMMAND_NAME} when",
        description="Show how a due time would be read, without adding a task.",
    )
    parser.add_argument(
        "words", nargs="+", help=f"the due time, as for --due: {ACCEPTED_FORMS_HELP}"
    )
    return parser


def list_parser() -> argparse.ArgumentParser:
    """Build the parser for ``list``: the active tasks, or one other view."""
    parser = argparse.ArgumentParser(
        prog=f"{COMMAND_NAME} list",
        description="Show the active tasks, most urgent first: priority, then soonest due time.",
    )
    views = parser.add_mutually_exclusive_group()
    views.add_argument(
        "--done", action="store_true", help="show the done tasks instead, latest first"
    )
    views.add_argument(
        "--bin", action="store_true", help="show the tasks in the bin instead, latest first"
    )
    return parser


def done_parser() -> argparse.ArgumentParser:
    """Build the parser for ``done``."""
    return _ids_parser(
        "done", "Mark tasks done. They leave the list and are kept: see 'list --done'."
    )


def rm_parser() -> argparse.ArgumentParser:
    """Build the parser for ``rm``."""
    return _ids_parser(
        "rm",
        "Move tasks to the bin. Nothing is erased: see 'list --bin', and 'restore' to undo.",
    )


def restore_parser() -> argparse.ArgumentParser:
    """Build the parser for ``restore``."""
    return _ids_parser("restore", "Take tasks out of the bin. A task that was done stays done.")


def _ids_parser(command: str, description: str) -> argparse.ArgumentParser:
    """Build a parser for a command that takes one or more task IDs."""
    parser = argparse.ArgumentParser(prog=f"{COMMAND_NAME} {command}", description=description)
    parser.add_argument(
        "ids",
        nargs="+",
        type=_task_id,
        metavar="ID",
        help="the task IDs, as '3' or '#3' (the second needs quotes in most shells)",
    )
    return parser


def _task_id(text: str) -> int:
    """Read one task ID for argparse, turning a bad one into a usage error."""
    try:
        return parse_task_id(text)
    except InvalidTaskIdError as error:
        raise argparse.ArgumentTypeError(str(error)) from error
