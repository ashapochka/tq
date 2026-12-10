"""The comparison ``record`` prints (ADR-44, design D5): ``format_comparison``."""

from dataclasses import replace

from team_lib import metrics_compare, metrics_record

format_comparison = metrics_compare.format_comparison
MetricsRow = metrics_record.MetricsRow

LABELS = [
    "area",
    "files",
    "functions",
    "code lines",
    "cc mean",
    "cc max",
    "mi mean",
    "statements",
    "branches",
    "branch %",
]
CURRENT_HASH = "abcdef1" + "0" * 33
PREVIOUS_HASH = "1234567" + "9" * 33


def make(area: str, **changes: object) -> MetricsRow:
    base = MetricsRow(
        time="2026-12-10T16:05:00Z",
        change="add-code-metrics",
        source="record",
        commit=CURRENT_HASH,
        tree_changes="no",
        area=area,
        files=60,
        functions=238,
        lines=3000,
        code=2275,
        logical=2000,
        comments=100,
        multiline_strings=200,
        blank=300,
        cc_mean=2.5,
        cc_max=12,
        mi_mean=83.41,
        mi_min=40.0,
        statements=1823,
        statements_covered=1800,
        branches=328,
        branches_covered=328,
        branch_percent=100.0,
        python="3.13.1",
        radon="6.0.1",
        coverage="7.6.0",
    )
    return replace(base, **changes)  # type: ignore[arg-type]  # the keyword names are checked by replace


def earlier(area: str, **changes: object) -> MetricsRow:
    return make(
        area,
        time="2026-12-09T10:00:00Z",
        change="prev-change",
        commit=PREVIOUS_HASH,
        **changes,
    )


def render(rows: list[list[str]]) -> list[str]:
    """The lines of a table: widths from the cells, ``area`` left, the rest right, 2 spaces."""
    widths = [max(len(row[i]) for row in rows) for i in range(len(LABELS))]
    return [
        "  ".join(
            [row[0].ljust(widths[0])]
            + [c.rjust(w) for c, w in zip(row[1:], widths[1:], strict=True)]
        )
        for row in rows
    ]


SRC_NOW = make("src")
SRC_BEFORE = earlier(
    "src",
    functions=237,
    code=2263,
    cc_mean=2.48,
    mi_mean=83.51,
    statements=1813,
    branches=326,
)
SCRIPTS_NOW = make(
    "scripts",
    files=10,
    functions=5,
    code=300,
    cc_mean=3.0,
    cc_max=9,
    mi_mean=70.0,
    branch_percent=97.5,
)
SCRIPTS_BEFORE = earlier(
    "scripts", files=13, functions=5, code=300, cc_mean=3.0, cc_max=7, mi_mean=70.0
)


def test_a_comparison_with_a_previous_run_shows_the_changes_in_the_exact_text() -> None:
    text = format_comparison([SRC_NOW, SCRIPTS_NOW], [SRC_BEFORE, SCRIPTS_BEFORE])

    expected = [
        "Code metrics of add-code-metrics at abcdef1, against prev-change at 1234567:",
        *render(
            [
                LABELS,
                [
                    "src",
                    "60 (0)",
                    "238 (+1)",
                    "2275 (+12)",
                    "2.50 (+0.02)",
                    "12 (0)",
                    "83.41 (-0.10)",
                    "1823 (+10)",
                    "328 (+2)",
                    "100.0",
                ],
                [
                    "scripts",
                    "10 (-3)",
                    "5 (0)",
                    "300 (0)",
                    "3.00 (+0.00)",
                    "9 (+2)",
                    "70.00 (+0.00)",
                    "1823 (0)",
                    "328 (0)",
                    "97.5",
                ],
            ]
        ),
    ]
    assert text.split("\n") == expected
    assert not text.endswith("\n")


def test_the_first_rows_of_a_record_end_the_first_line_so_and_show_no_change() -> None:
    text = format_comparison([SRC_NOW], [])

    assert text.split("\n") == [
        "Code metrics of add-code-metrics at abcdef1, the first rows of the record:",
        *render(
            [
                LABELS,
                [
                    "src",
                    "60",
                    "238",
                    "2275",
                    "2.50",
                    "12",
                    "83.41",
                    "1823",
                    "328",
                    "100.0",
                ],
            ]
        ),
    ]


def test_uncommitted_changes_are_named_in_the_first_line() -> None:
    first = format_comparison([replace(SRC_NOW, tree_changes="yes")], [SRC_BEFORE]).split("\n")[0]

    assert first == (
        "Code metrics of add-code-metrics at abcdef1 with uncommitted changes, "
        "against prev-change at 1234567:"
    )


def test_uncommitted_changes_are_named_in_the_first_line_of_a_first_record_too() -> None:
    first = format_comparison([replace(SRC_NOW, tree_changes="yes")], []).split("\n")[0]

    assert first == (
        "Code metrics of add-code-metrics at abcdef1 with uncommitted changes, "
        "the first rows of the record:"
    )


def test_an_empty_cell_is_a_dash_with_no_change_even_when_the_other_run_has_a_number() -> None:
    now = make(
        "tests",
        cc_mean=None,
        cc_max=None,
        mi_mean=None,
        statements=None,
        branches=None,
        branch_percent=None,
    )
    before = earlier("tests")

    lines = format_comparison([now], [before]).split("\n")

    assert (
        lines[2]
        == render(
            [LABELS, ["tests", "60 (0)", "238 (0)", "2275 (0)", "-", "-", "-", "-", "-", "-"]]
        )[1]
    )


def test_a_number_after_an_empty_previous_cell_shows_no_change() -> None:
    before = earlier("src", cc_mean=None, statements=None)

    lines = format_comparison([SRC_NOW], [before]).split("\n")

    assert (
        lines[2]
        == render(
            [
                LABELS,
                [
                    "src",
                    "60 (0)",
                    "238 (0)",
                    "2275 (0)",
                    "2.50",
                    "12 (0)",
                    "83.41 (+0.00)",
                    "1823",
                    "328 (0)",
                    "100.0",
                ],
            ]
        )[1]
    )


def test_an_area_the_previous_run_does_not_have_shows_no_change() -> None:
    lines = format_comparison([SRC_NOW, SCRIPTS_NOW], [SRC_BEFORE]).split("\n")

    assert "(" not in lines[3]
    assert "(" in lines[2]


def test_a_difference_that_rounds_to_zero_is_never_written_negative() -> None:
    now = make("src", mi_mean=0.3)
    before = earlier("src", mi_mean=0.1 + 0.2)

    line = format_comparison([now], [before]).split("\n")[2]

    assert "0.30 (+0.00)" in line
    assert "-0.00" not in line


def test_no_line_ends_with_a_space_and_the_columns_line_up() -> None:
    text = format_comparison([SRC_NOW, SCRIPTS_NOW], [SRC_BEFORE, SCRIPTS_BEFORE])

    lines = text.split("\n")[1:]
    assert not [line for line in lines if line.endswith(" ")]
    assert len({len(line) for line in lines}) == 1
    assert lines[0].startswith("area     ")
    assert lines[1].startswith("src      ")
    assert lines[2].startswith("scripts  ")
