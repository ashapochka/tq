"""Checker of the denied-command table in the hooked agents' files.

Shared by ``tests/tooling/unit/test_maker_commands.py`` and
``tests/shared/unit/test_maker_commands_shared.py``. The real guard runs on ``ROOT`` only when
``command_table_problems`` is called; nothing is read when this module is imported.
"""

import re

from claude_guard import decide
from guard_makers import maker_allows
from support.team_files import ROOT

HEADING = "## Commands the hook denies"
HEADER = "| Denied | Use instead |"
SEPARATOR = "|---|---|"
MAKER_FORMS = ("sed -n", '"', "|", "2>&1", "cd ")
REQUIRED_FORMS: dict[str, tuple[str, ...]] = {
    "test-bash": MAKER_FORMS,
    "code-bash": MAKER_FORMS,
    "ops-bash": MAKER_FORMS,
    "qa-bash": ("git -C", "cd ", '"', "|", "2>&1", "sed -n"),
}
SPAN = re.compile(r"`([^`]+)`")
# Stands in for a Markdown-escaped `\|` while the row is split on `|`.
PLACEHOLDER = "\x00"
NO_TABLE = f'no table under "{HEADING}"'


def table_start(lines: list[str]) -> int | None:
    """The index of the header line of the table under the heading, or None.

    The table is the first line starting with ``|`` after the heading and before the
    next line starting with ``#``; it needs the header and the separator.
    """
    if HEADING not in lines:
        return None
    first = lines.index(HEADING) + 1
    for i in range(first, len(lines)):
        if lines[i].startswith("#"):
            return None
        if lines[i].startswith("|"):
            right_header = lines[i].strip() == HEADER
            right_separator = i + 1 < len(lines) and lines[i + 1].strip() == SEPARATOR
            return i if right_header and right_separator else None
    return None


def table_rows(text: str) -> list[list[str]] | None:
    """The body rows of the table under the heading, or None when there is none.

    Each row is its list of cells. In a cell, ``\\|`` (the Markdown escape of a pipe)
    stands for ``|``.
    """
    lines = text.splitlines()
    start = table_start(lines)
    if start is None:
        return None
    rows: list[list[str]] = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        inner = line.replace("\\|", PLACEHOLDER).strip().strip("|")
        rows.append([c.replace(PLACEHOLDER, "|").strip() for c in inner.split("|")])
    return rows


def cell_command(n: int, cell: str, problems: list[str]) -> str | None:
    """The command when the cell is exactly one backticked span.

    Otherwise adds the problem for row ``n`` to ``problems`` and returns None.
    """
    match = SPAN.fullmatch(cell)
    if match is None:
        problems.append(f"row {n}: not one backticked command: {cell}")
        return None
    return match.group(1)


def command_table_problems(text: str, mode: str) -> list[str]:
    """Problems with an agent file's table of denied commands, against the maker guard
    in ``mode`` (``test-bash`` or ``code-bash``) run on ``ROOT``."""
    rows = table_rows(text)
    if rows is None:
        return [NO_TABLE]
    problems: list[str] = []
    denied: list[str] = []
    replacements: list[str] = []
    for n, row in enumerate(rows, start=1):
        if len(row) != 2:
            problems.append(f"row {n}: expected 2 cells, got {len(row)}")
            continue
        denied_cell, use_cell = row
        command = cell_command(n, denied_cell, problems)
        if command is not None:
            denied.append(command)
        if use_cell.startswith("the Read tool"):
            continue
        replacement = cell_command(n, use_cell, problems)
        if replacement is not None:
            replacements.append(replacement)
    problems += guard_problems(denied, replacements, mode)
    problems += [
        f"no denied example of: {form}"
        for form in REQUIRED_FORMS[mode]
        if not any(form in command for command in denied)
    ]
    return problems


def guard_allows(mode: str, command: str) -> bool:
    """Whether the real guard of ``mode`` allows ``command`` (a maker mode or ``qa-bash``)."""
    if mode == "qa-bash":
        decision = decide("qa-bash", {"tool_input": {"command": command}}, ROOT)
        return decision.kind == "allow"
    return maker_allows(mode, {"command": command}, ROOT)


def guard_problems(denied: list[str], replacements: list[str], mode: str) -> list[str]:
    """Problems where the guard disagrees with the table, denied commands first."""
    problems = [
        f"listed as denied, but the guard allows it: {command}"
        for command in denied
        if guard_allows(mode, command)
    ]
    problems += [
        f"listed as a replacement, but the guard denies it: {command}"
        for command in replacements
        if not guard_allows(mode, command)
    ]
    return problems
