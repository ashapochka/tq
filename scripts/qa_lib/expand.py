"""Expanding ``<RANGE:a-b>`` and ``<DIGITS:n>`` in a scenario command."""

from __future__ import annotations

import re

from qa_lib.model import ScenarioError

RANGE = re.compile(r"<RANGE:(\d+)-(\d+)>")
DIGITS = re.compile(r"<DIGITS:(\d+)>")


def expand_ranges(text: str) -> str:
    """Replace each ``<RANGE:a-b>`` with the numbers a to b separated by spaces.

    Raises:
        ScenarioError: If a range runs backwards.
    """

    def numbers(match: re.Match[str]) -> str:
        low, high = int(match.group(1)), int(match.group(2))
        if high < low:
            raise ScenarioError(f"range {match.group(0)} runs backwards")
        return " ".join(str(number) for number in range(low, high + 1))

    return RANGE.sub(numbers, text)


def expand_digits(text: str) -> str:
    """Replace each ``<DIGITS:n>`` with a 1 followed by n - 1 zeros.

    Raises:
        ScenarioError: If a digit run is empty.
    """

    def digits(match: re.Match[str]) -> str:
        count = int(match.group(1))
        if count < 1:
            raise ScenarioError(f"digits {match.group(0)} needs at least one digit")
        return "1" + "0" * (count - 1)

    return DIGITS.sub(digits, text)


def expand_command(text: str) -> str:
    """Expand ``<RANGE:a-b>`` and ``<DIGITS:n>`` in ``text``.

    Raises:
        ScenarioError: If a range runs backwards or a digit run is empty.
    """
    return expand_digits(expand_ranges(text))
