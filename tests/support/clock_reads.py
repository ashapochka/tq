"""Find the reads of the wall clock in a source text (shared by two architecture tests)."""

import ast
import re

CLOCK_METHODS = {"now", "utcnow", "today"}
"""Read the clock on any object: ``datetime.now()``, ``date.today()``."""
TIME_FUNCTIONS = {"time", "time_ns", "localtime", "gmtime", "ctime", "strftime"}
"""Read the clock on the name ``time``; ``moment.strftime(...)`` on a value is not a read."""
SQL_CLOCKS = re.compile(r"'now'|\bCURRENT_(?:TIMESTAMP|DATE|TIME)\b", re.IGNORECASE)


def clock_reads(source: str) -> list[str]:
    """Reads of the wall clock in ``source``, each by its name.

    Calls of ``now``, ``utcnow`` and ``today`` on any object; of ``time``, ``time_ns``,
    ``localtime``, ``gmtime``, ``ctime`` and ``strftime`` on the name ``time``; and SQL
    string literals holding ``'now'``, ``CURRENT_TIMESTAMP``, ``CURRENT_DATE`` or
    ``CURRENT_TIME`` (reported as ``sql <text>``).
    """
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attr, owner = node.func.attr, node.func.value
            on_time = isinstance(owner, ast.Name) and owner.id == "time"
            if attr in CLOCK_METHODS or (attr in TIME_FUNCTIONS and on_time):
                found.append(attr)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            found += [f"sql {match.lower()}" for match in SQL_CLOCKS.findall(node.value)]
    return found
