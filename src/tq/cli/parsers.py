"""Argument parsers of the top level, of list, done, undo, rm, restore, dup and the task ID form.

Also the dash-word rule they share with add and when.

The parsers of add and when are in ``capture_parsers``, those of purge and watch in their
own modules.

Part of the presentation layer (see ``tq.cli``). These functions only describe
and read arguments; running a command is done in ``tq.cli``.
"""

import argparse
import re

from tq.domain.due import ACCEPTED_FORMS_HELP
from tq.domain.errors import InvalidTaskIdError
from tq.domain.task_ids import parse_task_id


def dash_digit_words_are_values(parser: argparse.ArgumentParser) -> None:
    """Make a word that starts with a dash and a digit (``-1h``, ``-5``) a value, never an option.

    argparse already does this for words that are whole negative numbers. It decides with a
    private pattern, ``_negative_number_matcher``, which has no public setting; widening it to
    a dash and a digit is the smallest way to cover ``-1h`` too. The test
    ``tests/unit/test_cli_dash_words.py`` runs the real command line, so it fails if a later
    Python stops using the pattern.

    Args:
        parser: The parser to change.
    """
    parser._negative_number_matcher = re.compile(r"^-\d")


def top_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser that only describes the available commands (for help text)."""
    parser = argparse.ArgumentParser(
        prog=program,
        allow_abbrev=False,
        usage=f"{program} <command> [options]",
        description="A minimalist task tracker.",
        epilog=(
            "commands:\n"
            f"  add      add a task (see '{program} add --help')\n"
            f"  dup      add a copy of a task, with a new due time if given (--due)\n"
            f"  list     show the active tasks, most urgent first (--done, --bin for the others)\n"
            f"  ID       show tasks by ID; with --due, give them a new due time "
            f"(see '{program} 1 --help')\n"
            f"  done     mark tasks done; they leave the list and are kept\n"
            f"  undo     put done tasks back on the list\n"
            f"  rm       move tasks to the bin; nothing is erased\n"
            f"  restore  take tasks out of the bin\n"
            f"  purge    erase tasks in the bin for good; asks first\n"
            f"  when     show how a due time would be read, without adding a task\n"
            f"  watch    remind you of tasks as they come due (--once for a shell prompt)"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version",
        action="store_true",  # only listed in the help; ``_dispatch`` answers it
        help="show the installed version and exit",
    )
    return parser


def id_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for the task ID form: task IDs, then an optional --due."""
    parser = argparse.ArgumentParser(
        prog=program,
        usage=f"{program} ID [ID ...] [--due WORD [WORD ...]]",
        description="Show tasks by ID, or give them a new due time with --due.",
        allow_abbrev=False,
    )
    dash_digit_words_are_values(parser)
    parser.add_argument(
        "ids",
        nargs="+",
        type=task_id_argument,
        metavar="ID",
        help="the task IDs, as '3' or '#3' (the second needs quotes in most shells)",
    )
    parser.add_argument(
        "--due",
        nargs="+",
        metavar="WORD",
        help=(
            "the new due time; all following words up to the next option are read: "
            f"{ACCEPTED_FORMS_HELP}; "
            "or none to remove the due time"
        ),
    )
    return parser


def dup_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``dup``: one task ID, then an optional --due."""
    parser = argparse.ArgumentParser(
        prog=f"{program} dup",
        description=(
            "Add a copy of a task as a new active task, with the same title and priority. "
            "Without --due the copy has no due time."
        ),
        allow_abbrev=False,
    )
    dash_digit_words_are_values(parser)
    parser.add_argument(
        "id",
        type=task_id_argument,
        metavar="ID",
        help="the task to copy, as '3' or '#3' (the second needs quotes in most shells)",
    )
    parser.add_argument(
        "--due",
        nargs="+",
        metavar="WORD",
        help=(
            "the copy's due time; all following words up to the next option are read: "
            f"{ACCEPTED_FORMS_HELP}; "
            "or none for no due time"
        ),
    )
    return parser


def list_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``list``: the active tasks, or one other view."""
    parser = argparse.ArgumentParser(
        prog=f"{program} list",
        description="Show the active tasks, most urgent first: priority, then soonest due time.",
        allow_abbrev=False,
    )
    views = parser.add_mutually_exclusive_group()
    views.add_argument(
        "--done", action="store_true", help="show the done tasks instead, latest first"
    )
    views.add_argument(
        "--bin", action="store_true", help="show the tasks in the bin instead, latest first"
    )
    return parser


def done_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``done``, named after the configured ``program``."""
    return _ids_parser(
        program, "done", "Mark tasks done. They leave the list and are kept: see 'list --done'."
    )


def undo_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``undo``, named after the configured ``program``."""
    return _ids_parser(
        program, "undo", "Put done tasks back on the list, as they were before 'done'."
    )


def rm_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``rm``, named after the configured ``program``."""
    return _ids_parser(
        program,
        "rm",
        "Move tasks to the bin. Nothing is erased: see 'list --bin', and 'restore' to undo.",
    )


def restore_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``restore``, named after the configured ``program``."""
    return _ids_parser(
        program, "restore", "Take tasks out of the bin. A task that was done stays done."
    )


def _ids_parser(program: str, command: str, description: str) -> argparse.ArgumentParser:
    """Build a parser for the subcommand ``command`` that takes one or more task IDs."""
    parser = argparse.ArgumentParser(
        prog=f"{program} {command}", description=description, allow_abbrev=False
    )
    parser.add_argument(
        "ids",
        nargs="+",
        type=task_id_argument,
        metavar="ID",
        help="the task IDs, as '3' or '#3' (the second needs quotes in most shells)",
    )
    return parser


def task_id_argument(text: str) -> int:
    """Read one task ID (``3`` or ``#3``) for argparse; a bad one is a usage error.

    Raises:
        argparse.ArgumentTypeError: The word is not a valid task ID.
    """
    try:
        return parse_task_id(text)
    except InvalidTaskIdError as error:
        raise argparse.ArgumentTypeError(str(error)) from error
