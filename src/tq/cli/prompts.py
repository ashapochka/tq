"""Presentation layer: asking the user a question at the terminal.

Prompts go to standard error, so that standard output holds only results.
"""

import sys
from typing import TextIO


def ask(question: str, stdin: TextIO) -> str:
    """Write ``question`` on standard error and read one line of the answer.

    The prompt's line is ended on standard error after the answer is read, unless the
    answer was typed at a terminal with a line end, which the terminal's echo already
    ends: so what follows always starts on its own line.

    Args:
        question: The prompt, written as is (no line end is added).
        stdin: Where the answer is read from.

    Returns:
        The line read, with its line end if it had one; ``""`` at the end of input.
    """
    print(question, end="", file=sys.stderr, flush=True)
    answer = stdin.readline()
    if not (stdin.isatty() and answer.endswith("\n")):
        print(file=sys.stderr)
    return answer
