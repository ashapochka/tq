"""Compare expected output lines with actual ones.

Expected lines may hold ``<TIME>``, ``<ANY>``, ``<version>``, ``<DIGITS:n>`` and ``...``.
"""

from __future__ import annotations

import re
import tomllib
from functools import cache
from pathlib import Path

from qa_lib.expand import expand_digits

CONFIGURATION = Path(__file__).resolve().parents[2] / "src" / "tq" / "config.toml"
TIME_PATTERN = r"[A-Z][a-z]{2} \d{1,2} [A-Z][a-z]{2}(?: \d{4})? \d{2}:\d{2}"


def match_lines(expected: list[str], actual: list[str]) -> str | None:
    """Compare expected lines with actual lines.

    Args:
        expected: Expected lines, which may hold ``<TIME>``, ``<ANY>``, ``<version>`` (the
            configured version) and ``...`` lines.
        actual: The lines actually printed.

    Returns:
        ``None`` if they match, otherwise a one-line description of the first difference.
    """
    if _matches(tuple(expected), tuple(actual)):
        return None
    for index, (want, got) in enumerate(zip(expected, actual, strict=False)):
        if want == "...":
            break
        if not _line_regex(want).fullmatch(got):
            return f"line {index + 1}: expected {want!r}, got {got!r}"
    return f"expected {len(expected)} line(s) {expected!r}, got {len(actual)} line(s) {actual!r}"


@cache
def _configured_version() -> str:
    """Return ``project.version`` of ``src/tq/config.toml``, read once."""
    text = CONFIGURATION.read_text(encoding="utf-8")
    return str(tomllib.loads(text)["project"]["version"])


@cache
def _line_regex(expected: str) -> re.Pattern[str]:
    """Turn an expected line into a regular expression.

    ``<version>`` becomes the configured version and is matched literally, like any other
    text; ``<TIME>`` and ``<ANY>`` become patterns.
    """
    text = expand_digits(expected).replace("<version>", _configured_version())
    parts = re.split(r"(<TIME>|<ANY>)", text)
    pattern = "".join(
        TIME_PATTERN if part == "<TIME>" else ".*" if part == "<ANY>" else re.escape(part)
        for part in parts
    )
    return re.compile(pattern)


@cache
def _matches(expected: tuple[str, ...], actual: tuple[str, ...]) -> bool:
    """Whether the actual lines fit the expected pattern, trying every length for ``...``."""
    if not expected:
        return not actual
    if expected[0] == "...":
        return any(_matches(expected[1:], actual[skip:]) for skip in range(len(actual) + 1))
    return (
        bool(actual)
        and bool(_line_regex(expected[0]).fullmatch(actual[0]))
        and _matches(expected[1:], actual[1:])
    )
