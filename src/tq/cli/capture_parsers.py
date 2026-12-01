"""Argument parsers of ``add`` and ``when``: the words of a title and of a due time.

Part of the presentation layer (see ``tq.cli``).
"""

import argparse
import re

from tq.domain.due import ACCEPTED_FORMS_HELP
from tq.render.hints import format_dash_title_hint, format_priority_hint, format_when_hint

_PRIORITY_OPTIONS = ("-p", "--priority")


def split_at_double_dash(argv: list[str]) -> tuple[list[str], list[str]]:
    """Split the arguments at the first ``--``: what is before it, and what is after it.

    Everything after ``--`` is title words, even if it looks like an option.
    """
    if "--" not in argv:
        return argv, []
    index = argv.index("--")
    return argv[:index], argv[index + 1 :]


def _dash_digit_words_are_values(parser: argparse.ArgumentParser) -> None:
    """Make a word that starts with a dash and a digit (``-1h``, ``-5``) a value, never an option.

    argparse already does this for words that are whole negative numbers. It decides with a
    private pattern, ``_negative_number_matcher``, which has no public setting; widening it to
    a dash and a digit is the smallest way to cover ``-1h`` too. The test
    ``tests/unit/test_cli_dash_words.py`` runs the real command line, so it fails if a later
    Python stops using the pattern.
    """
    parser._negative_number_matcher = re.compile(r"^-\d")


def add_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for the options of ``add``."""
    parser = argparse.ArgumentParser(
        prog=f"{program} add", description="Add a task.", allow_abbrev=False
    )
    _dash_digit_words_are_values(parser)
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


def read_add_arguments(argv: list[str], program: str) -> argparse.Namespace:
    """Read the arguments of ``add``; a usage error carries a hint where a word looks misplaced.

    A first word like ``-pizza`` gets a title hint, and one starting with ``-p`` also a
    priority hint. A ``-p`` or ``--priority`` without a value gets the priority hint.
    """
    parser = add_parser(program)
    if "-h" in argv or "--help" in argv:
        parser.print_help()
        parser.exit()
    lookalike = _short_option_lookalike(argv)
    if lookalike is not None:
        hint = format_dash_title_hint(program, lookalike)
        message = f"unrecognized arguments: {lookalike}\n{hint}"
        if lookalike.startswith("-p"):
            message += f"\n{format_priority_hint(program)}"
        parser.error(message)
    if _priority_value_missing(argv):
        parser.error(
            "argument -p/--priority: expected one argument\n" + format_priority_hint(program)
        )
    args, extras = parser.parse_known_intermixed_args(argv)
    if extras:
        message = f"unrecognized arguments: {' '.join(extras)}"
        if extras[0].startswith("-") and not extras[0].startswith("--"):
            message += f"\n{format_dash_title_hint(program, extras[0])}"
        parser.error(message)
    return args


def _short_option_lookalike(argv: list[str]) -> str | None:
    """The first word that argparse would read as a short option plus text, like ``-pizza``.

    argparse reads ``-pizza`` as ``-p izza`` and ``-hot`` as ``-h``; such a word is more likely
    a title word, so it is refused. Dash-digit words (``-5``, ``-1h``) are values, a bare
    two-character option (``-p``, ``-x``) is left to argparse, and the value right after
    ``-p`` or ``--priority`` is not a lookalike.
    """
    previous = ""
    for word in argv:
        is_value_of_priority = previous in _PRIORITY_OPTIONS
        previous = word
        if is_value_of_priority:
            continue
        one_dash = word.startswith("-") and not word.startswith("--")
        if one_dash and len(word) > 2 and not word[1].isdigit():
            return word
    return None


def _priority_value_missing(argv: list[str]) -> bool:
    """Whether ``-p`` or ``--priority`` is last, or is followed by an option-like word."""
    for index, word in enumerate(argv):
        if word not in _PRIORITY_OPTIONS:
            continue
        if index + 1 == len(argv):
            return True
        following = argv[index + 1]
        is_dash_digit = len(following) > 1 and following[1].isdigit()
        if following.startswith("-") and not is_dash_digit:
            return True
    return False


def when_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``when``."""
    parser = argparse.ArgumentParser(
        prog=f"{program} when",
        usage=f"{program} when [-h] words [words ...]",
        description="Show how a due time would be read, without adding a task.",
        allow_abbrev=False,
    )
    _dash_digit_words_are_values(parser)
    # nargs="*", not "+": argparse reports a missing word before an unknown option, and
    # `when` must name the unknown option (see ``read_when_words``).
    parser.add_argument(
        "words", nargs="*", help=f"the due time, as for --due: {ACCEPTED_FORMS_HELP}"
    )
    return parser


def read_when_words(argv: list[str], program: str) -> list[str]:
    """Read the words of ``when``: a usage error names an unknown option, or a missing word."""
    parser = when_parser(program)
    args, extras = parser.parse_known_args(argv)
    if extras:
        parser.error(f"unrecognized arguments: {' '.join(extras)}\n{format_when_hint(program)}")
    if not args.words:
        parser.error("the following arguments are required: words")
    words: list[str] = args.words
    return words
