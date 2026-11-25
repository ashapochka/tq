"""Expanding ``<RANGE:a-b>`` in a scenario command into the numbers a to b."""

from __future__ import annotations

import re

from qa_lib.transcript import ScenarioError

RANGE = re.compile(r"<RANGE:(\d+)-(\d+)>")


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
