"""Checks the table of denied commands in the hooked agents' files (makers and QA).

Each hooked agent file lists commands its hook denies, each with a replacement the
hook allows. These tests run every listed command through the real guard
(``maker_allows`` or ``decide``), so the table cannot drift from the guard. Like
``test_team_docs.py``, this file holds the checker, tests of the checker on small
samples, and tests of the repository's files.
"""

import re

import pytest

from claude_guard import decide
from guard_makers import maker_allows
from support.team_files import AGENTS, ROOT

HEADING = "## Commands the hook denies"
HEADER = "| Denied | Use instead |"
SEPARATOR = "|---|---|"
MAKER_FORMS = ("git ls-files", "--collect-only", "sed -n", '"', "|", "2>&1", "cd ")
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


GOOD_ROWS = [
    "| `git ls-files tests` | `find tests -name 'test_*.py'` |",
    "| `uv run pytest --collect-only -q tests/unit/test_example.py` |"
    " `grep -n 'def test_' tests/unit/test_example.py` |",
    "| `sed -n 10,40p tests/unit/test_example.py` | the Read tool, with `offset` and `limit` |",
    "| `grep -rn \"def test_\" tests` | `grep -rn 'def test_' tests` |",
    "| `uv run pytest tests/unit/test_example.py 2>&1 \\| tail -5` |"
    " `uv run pytest tests/unit/test_example.py -q --tb=line -rf` |",
    "| `cd tests && ls support` | `ls tests/support` |",
]
SED_ROW = 2
CD_ROW = 5


def sample(rows: list[str], header: str = HEADER, separator: str = SEPARATOR) -> str:
    """An agent file's section holding the given body rows."""
    lines = [HEADING, "", "Each command on the left is denied.", "", header, separator]
    return "\n".join([*lines, *rows, "", "Next paragraph.", ""])


def test_a_good_table_has_no_problems() -> None:
    assert command_table_problems(sample(GOOD_ROWS), "test-bash") == []


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("# Agent\n\nNo section here.\n", [NO_TABLE], id="no heading"),
        pytest.param(f"{HEADING}\n\nOne sentence.\n\nNext.\n", [NO_TABLE], id="heading, no table"),
        pytest.param(sample(GOOD_ROWS, header="| Other | Header |"), [NO_TABLE], id="wrong header"),
        pytest.param(sample(GOOD_ROWS, separator="| a | b |"), [NO_TABLE], id="wrong separator"),
        pytest.param(
            f"{HEADING}\n\nOne sentence.\n\n## Later\n\n{HEADER}\n{SEPARATOR}\n{GOOD_ROWS[0]}\n",
            [NO_TABLE],
            id="table only under a later heading",
        ),
        pytest.param(f"{HEADING}\n\n{HEADER}\n", [NO_TABLE], id="header on the last line"),
        pytest.param(
            sample([*GOOD_ROWS, "| bad one | bad two |"]),
            [
                "row 7: not one backticked command: bad one",
                "row 7: not one backticked command: bad two",
            ],
            id="both cells of a row bad, denied cell first",
        ),
        pytest.param(
            sample([*GOOD_ROWS, "| `a` | `b` | `c` |"]),
            ["row 7: expected 2 cells, got 3"],
            id="row of three cells",
        ),
        pytest.param(
            sample([*GOOD_ROWS, "| not backticked | `ls tests` |"]),
            ["row 7: not one backticked command: not backticked"],
            id="denied cell not a command",
        ),
        pytest.param(
            sample([*GOOD_ROWS, "| `git ls-files tests` | two `ls tests` spans |"]),
            ["row 7: not one backticked command: two `ls tests` spans"],
            id="replacement cell not a command",
        ),
        pytest.param(
            sample([*GOOD_ROWS, "| `ls tests` | `ls tests` |"]),
            ["listed as denied, but the guard allows it: ls tests"],
            id="guard allows a denied command",
        ),
        pytest.param(
            sample([*GOOD_ROWS, "| `git ls-files tests` | `git ls-files src` |"]),
            ["listed as a replacement, but the guard denies it: git ls-files src"],
            id="guard denies a replacement",
        ),
        pytest.param(
            sample(GOOD_ROWS[:SED_ROW] + GOOD_ROWS[SED_ROW + 1 :]),
            ["no denied example of: sed -n"],
            id="missing required form",
        ),
    ],
)
def test_each_problem_is_reported_alone(text: str, expected: list[str]) -> None:
    assert command_table_problems(text, "test-bash") == expected


def test_problems_come_in_order_row_then_guard_then_forms() -> None:
    rows = [
        *GOOD_ROWS[:CD_ROW],
        "| not backticked | `ls tests` |",
        "| `ls tests` | `git ls-files src` |",
    ]
    assert command_table_problems(sample(rows), "test-bash") == [
        "row 6: not one backticked command: not backticked",
        "listed as denied, but the guard allows it: ls tests",
        "listed as a replacement, but the guard denies it: git ls-files src",
        "no denied example of: cd ",
    ]


def test_an_escaped_pipe_is_read_as_a_pipe() -> None:
    assert table_rows(sample(["| `a \\| b` | `ls tests` |"])) == [["`a | b`", "`ls tests`"]]


def test_the_read_tool_replacement_is_not_checked() -> None:
    row = "| `sed -n 1,2p tests/x.py` | the Read tool, anything after |"
    rows = [*GOOD_ROWS[:SED_ROW], row, *GOOD_ROWS[SED_ROW + 1 :]]
    assert command_table_problems(sample(rows), "test-bash") == []


QA_ROWS = [
    "| `git -C /home/user/project diff --stat HEAD` | `git diff --stat HEAD -- qa` |",
    "| `cd qa && ls scenarios` | `ls qa/scenarios` |",
    "| `grep -rn \"Given\" qa/scenarios` | `grep -rn 'Given' qa/scenarios` |",
    "| `grep -rn 'Given' qa/scenarios \\| head` | `grep -rn -m 5 'Given' qa/scenarios` |",
    "| `grep -rn 'Given' qa/scenarios 2>&1` | `grep -rn 'Given' qa/scenarios` |",
    "| `cat qa/LOG.md \\| tail -30` | `tail -n 30 qa/LOG.md` |",
    "| `sed -n 10,40p qa/LOG.md` | the Read tool, with `offset` and `limit` |",
]


def test_a_good_qa_table_has_no_problems() -> None:
    assert command_table_problems(sample(QA_ROWS), "qa-bash") == []


def test_a_qa_table_without_a_git_c_row_misses_that_form() -> None:
    assert command_table_problems(sample(QA_ROWS[1:]), "qa-bash") == [
        "no denied example of: git -C"
    ]


def test_a_qa_table_row_the_guard_allows_is_reported() -> None:
    rows = [*QA_ROWS, "| `ls qa` | `ls qa/scenarios` |"]
    assert command_table_problems(sample(rows), "qa-bash") == [
        "listed as denied, but the guard allows it: ls qa"
    ]


@pytest.mark.parametrize(
    "agent", ["test-engineer", "software-engineer", "devops-engineer", "qa-engineer"]
)
def test_the_agent_file_table_matches_the_guard(agent: str) -> None:
    text = (AGENTS / f"{agent}.md").read_text(encoding="utf-8")
    # The hook command is a YAML double-quoted string, so its inner quotes appear as \" in
    # the file: ...claude_guard.py\" test-bash
    mode = re.search(r'claude_guard\.py\\" (\S+-bash)', text)
    assert mode is not None
    assert command_table_problems(text, mode.group(1)) == []
