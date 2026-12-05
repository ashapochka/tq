"""Checks the table of denied commands in the hooked agents' files (makers and QA).

Each hooked agent file lists commands its hook denies, each with a replacement the
hook allows. These tests run every listed command through the real guard
(``maker_allows`` or ``decide``), so the table cannot drift from the guard. Like
``test_team_docs.py``, this file holds the checker, tests of the checker on small
samples, and tests of the repository's files.
"""

import pytest

from support.command_tables import (
    HEADER,
    HEADING,
    NO_TABLE,
    SEPARATOR,
    command_table_problems,
    table_rows,
)

GOOD_ROWS = [
    "| `git status > out.txt` | `git status` |",
    "| `cat tests/unit/test_example.py \\| head` | `head tests/unit/test_example.py` |",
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
            sample([*GOOD_ROWS, "| `git status > out.txt` | two `ls tests` spans |"]),
            ["row 7: not one backticked command: two `ls tests` spans"],
            id="replacement cell not a command",
        ),
        pytest.param(
            sample([*GOOD_ROWS, "| `ls tests` | `ls tests` |"]),
            ["listed as denied, but the guard allows it: ls tests"],
            id="guard allows a denied command",
        ),
        pytest.param(
            sample([*GOOD_ROWS, "| `git status > out.txt` | `git status > src.txt` |"]),
            ["listed as a replacement, but the guard denies it: git status > src.txt"],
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
        "| `ls tests` | `git status > src.txt` |",
    ]
    assert command_table_problems(sample(rows), "test-bash") == [
        "row 6: not one backticked command: not backticked",
        "listed as denied, but the guard allows it: ls tests",
        "listed as a replacement, but the guard denies it: git status > src.txt",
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
