"""The real-data guard's texts, its test data home, and how it reads ``XDG_DATA_HOME`` (L-45).

The project hook sends every command it reads as running ``tq`` to a test database, by
exporting ``XDG_DATA_HOME`` on a line before the command, and asks only when a command may
reach the real data anyway. ``claude_guard`` decides; this module holds what it says, where
the test data lives, and which uses of ``XDG_DATA_HOME`` are safe. A guard script: only the
Lead edits it.
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path

# env with an option that empties the environment, or Python's env= (subprocess).
_CLEARS_ENVIRONMENT = re.compile(
    r"\benv(?:\s+-\S+)*\s+(?:-i|--ignore-environment|-)(?=\s|$)|\benv\s*="
)
# The name, alone or right after env's -u option (-uXDG_DATA_HOME).
_DATA_HOME = re.compile(r"(?:(?<=-u)|(?<!\w))XDG_DATA_HOME\b")
_VALUE_ENDS = set(";&|)<>`")

REAL_DATA = "~/.local/share/tq/tq.db"
TEST_DATA = "~/.local/share/tq-test/tq/tq.db"
REAL_HOME_REASON = (
    "This command points XDG_DATA_HOME at your real data, so tq would use your real task "
    f"database ({REAL_DATA}). Approve only if you mean your real data; without XDG_DATA_HOME "
    f"the command runs against the test database ({TEST_DATA})."
)
# The fail-safe answer when the guard cannot read its input.
ASK_REASON = (
    f"This command runs tq, which would use your real task database ({REAL_DATA}). "
    "For experiments put XDG_DATA_HOME=$(mktemp -d) in front of it; approve only if you "
    "mean your real data."
)


def sandbox_data_home() -> Path:
    """The data home of tq's test database: ``~/.local/share/tq-test``."""
    return Path.home() / ".local" / "share" / "tq-test"


def sandboxed(command: str, data_home: Path) -> str:
    """The command with ``XDG_DATA_HOME`` exported to ``data_home`` on a line before it.

    On its own line, the export cannot join a word of the command.
    """
    return f"export XDG_DATA_HOME={shlex.quote(str(data_home))}\n{command}"


def may_reach_real_data(command: str, home: Path) -> bool:
    """Whether a command clears the environment or mentions ``XDG_DATA_HOME`` unsafely.

    A safe mention reads it (``$XDG_DATA_HOME``) or assigns it a value that is absolute and
    is not the real data home under ``home``. Anything else counts, such as ``unset``,
    ``env -u``, ``export -n``, or an empty, relative or real value. The raw text is read, so
    this errs on the side of asking.
    """
    if _CLEARS_ENVIRONMENT.search(command):
        return True
    return not all(_safe_mention(command, found, home) for found in _DATA_HOME.finditer(command))


def _safe_mention(text: str, found: re.Match[str], home: Path) -> bool:
    """Whether one mention of ``XDG_DATA_HOME`` reads it or sets it to another absolute home."""
    before = text[: found.start()]
    if before.endswith(("$", "${")):
        return True
    if not text.startswith("=", found.end()):
        return False
    quote = before[-1:] if before.endswith(("'", '"')) else ""
    return _other_absolute_home(_assigned_value(text[found.end() + 1 :], quote), home)


def _assigned_value(rest: str, quote: str) -> str:
    """An assignment's value with its quotes, up to an unquoted space or shell operator.

    ``quote`` is the quote the assignment began in, if any; it is kept as the first character.
    """
    value = quote
    for char in rest:
        if quote:
            quote = "" if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char.isspace() or char in _VALUE_ENDS:
            break
        value += char
    return value


def _other_absolute_home(raw: str, home: Path) -> bool:
    """Whether a data home value is absolute after expansion and is not the real data home.

    A quoted ``~`` is not expanded, and ``tq`` uses the real data for any value that is not
    absolute.
    """
    if raw.startswith(("'~", '"~')):
        return False
    value = raw.replace("'", "").replace('"', "")
    for prefix in ("${HOME}", "$HOME", "~"):
        if value == prefix or value.startswith(f"{prefix}/"):
            value = str(home) + value[len(prefix) :]
            break
    if not value.startswith(("/", "$")):
        return False
    return value.rstrip("/") != f"{home}/.local/share"
