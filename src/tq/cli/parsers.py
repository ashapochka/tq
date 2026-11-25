"""Argument parsers of the command line: what each command accepts, and the help text.

Part of the presentation layer (see ``tq.cli``). These functions only describe
and read arguments; running a command is done in ``tq.cli``.
"""

import argparse

from tq import COMMAND_NAME
from tq.domain.due import ACCEPTED_FORMS_HELP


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
            f"  add    add a task (see '{COMMAND_NAME} add --help')\n"
            f"  list   show the stored tasks, most urgent first\n"
            f"  when   show how a due time would be read, without adding a task"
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
    """Build the parser for ``list``, which takes no arguments."""
    return argparse.ArgumentParser(
        prog=f"{COMMAND_NAME} list",
        description="Show the stored tasks, most urgent first: priority, then soonest due time.",
    )
