"""Tests of the chart helper (D9): the returned figures are read, never compared as images."""

import math
import re
from collections.abc import Iterator
from itertools import pairwise

import matplotlib.pyplot as plt
import pytest
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import team_charts
from team_lib import metrics_analysis


@pytest.fixture(autouse=True)
def agg_backend() -> Iterator[None]:
    """Draw on the Agg backend and close every figure after the test."""
    plt.switch_backend("Agg")
    yield
    plt.close("all")


def labels_top_to_bottom(fig: Figure) -> list[str]:
    """The y tick labels of the chart, the topmost first."""
    (ax,) = fig.axes
    fig.canvas.draw()
    pairs = [
        (ax.transData.transform((0, tick))[1], label.get_text())
        for tick, label in zip(ax.get_yticks(), ax.get_yticklabels(), strict=True)
    ]
    return [text for _, text in sorted(pairs, reverse=True)]


def segments_by_label(ax: Axes) -> dict[str, list[tuple[float, float]]]:
    """Per tick label, the (left, width) of the bars drawn on its row, left to right."""
    ticks = dict(zip(ax.get_yticks(), (t.get_text() for t in ax.get_yticklabels()), strict=True))
    found: dict[str, list[tuple[float, float]]] = {label: [] for label in ticks.values()}
    for bar in ax.patches:
        middle = bar.get_y() + bar.get_height() / 2
        label = next(text for tick, text in ticks.items() if abs(tick - middle) < 1e-6)
        found[label].append((bar.get_x(), bar.get_width()))
    return {label: sorted(parts) for label, parts in found.items()}


def widths(ax: Axes) -> dict[str, list[float]]:
    return {label: [w for _, w in parts] for label, parts in segments_by_label(ax).items()}


def legend_texts(fig: Figure) -> list[str]:
    (ax,) = fig.axes
    legends = [ax.get_legend(), *fig.legends]
    return [text.get_text() for legend in legends if legend for text in legend.get_texts()]


def all_texts(fig: Figure) -> list[str]:
    (ax,) = fig.axes
    return [t.get_text() for t in [*fig.texts, *ax.texts]]


# --- bars ----------------------------------------------------------------------


def test_bars_draws_the_title_unit_and_one_bar_per_row() -> None:
    fig = team_charts.bars("Agent cost (USD)", [("lead", 5.0), ("coder", 2.5)], "USD")
    (ax,) = fig.axes
    assert ax.get_title() == "Agent cost (USD)"
    assert ax.get_xlabel() == "USD"
    assert widths(ax) == {"lead": [5.0], "coder": [2.5]}


def test_bars_lists_the_labels_top_to_bottom_in_the_order_given() -> None:
    fig = team_charts.bars("t", [("c", 1.0), ("a", 3.0), ("b", 2.0)], "s")
    assert labels_top_to_bottom(fig) == ["c", "a", "b"]


def test_bars_returns_a_figure() -> None:
    assert isinstance(team_charts.bars("t", [("a", 1.0)], "s"), Figure)


def test_bars_sizes_the_figure_to_the_number_of_labels() -> None:
    for count in (1, 4, 10):
        fig = team_charts.bars("t", [(f"l{i}", 1.0) for i in range(count)], "s")
        assert tuple(fig.get_size_inches()) == pytest.approx((8, 1.2 + 0.35 * count))


def test_bars_writes_the_note_under_the_chart() -> None:
    fig = team_charts.bars("t", [("a", 1.0)], "s", note="from 3 changes")
    assert "from 3 changes" in all_texts(fig)


# --- long labels (D9) ---------------------------------------------------------------


def test_bars_cuts_a_label_of_61_characters_to_an_ellipsis_and_its_last_59() -> None:
    label = "".join(chr(ord("a") + i % 26) for i in range(61))
    fig = team_charts.bars("t", [(label, 1.0)], "s")
    (cut,) = labels_top_to_bottom(fig)
    assert cut == "…" + label[-59:]
    assert len(cut) == 60


def test_bars_leaves_a_label_of_60_characters_whole() -> None:
    label = "x" * 60
    assert labels_top_to_bottom(team_charts.bars("t", [(label, 1.0)], "s")) == [label]


def test_bars_does_not_change_the_value_of_a_cut_label() -> None:
    label = "y" * 80
    (ax,) = team_charts.bars("t", [(label, 4.5)], "s").axes
    assert widths(ax) == {"…" + "y" * 59: [4.5]}


def test_stacked_bars_cut_a_long_legend_entry_the_same_way() -> None:
    entry = "".join(chr(ord("a") + i % 26) for i in range(70))
    fig = team_charts.bars("t", [], "u", stacks=[("x", [1.0, 2.0])], legend=[entry, "short"])
    assert sorted(legend_texts(fig)) == sorted(["…" + entry[-59:], "short"])


def test_ranges_cuts_a_long_row_label_the_same_way() -> None:
    label = "".join(chr(ord("a") + i % 26) for i in range(75))
    fig = team_charts.ranges("t", [(label, 1.0, 2.0, 1.5)], "u")
    assert labels_top_to_bottom(fig) == ["…" + label[-59:]]


# --- stacked bars -----------------------------------------------------------------


def test_stacked_bars_draw_one_segment_per_legend_entry_and_a_legend() -> None:
    fig = team_charts.bars(
        "Cost per day",
        [],
        "USD",
        stacks=[("2026-11-01", [3.0, 1.0]), ("2026-11-02", [0.5, 4.0])],
        legend=["Lead sessions", "agents"],
    )
    (ax,) = fig.axes
    assert widths(ax) == {"2026-11-01": [3.0, 1.0], "2026-11-02": [0.5, 4.0]}
    assert sorted(legend_texts(fig)) == ["Lead sessions", "agents"]


def test_stacked_segments_sit_end_to_end() -> None:
    fig = team_charts.bars("t", [], "u", stacks=[("x", [3.0, 1.0])], legend=["first", "second"])
    (ax,) = fig.axes
    ((first, second),) = segments_by_label(ax).values()
    assert first[0] == 0
    assert second[0] == pytest.approx(first[0] + first[1])
    assert first[1] + second[1] == pytest.approx(4.0)


def test_stacked_bars_list_the_labels_in_the_order_given() -> None:
    fig = team_charts.bars("t", [], "u", stacks=[("z", [1.0]), ("y", [2.0])], legend=["only"])
    assert labels_top_to_bottom(fig) == ["z", "y"]


def test_a_stack_of_the_wrong_length_is_refused_with_its_label() -> None:
    with pytest.raises(ValueError, match=re.escape("stack 'b' has 1 values for 2 legend entries")):
        team_charts.bars("t", [], "u", stacks=[("a", [1.0, 2.0]), ("b", [1.0])], legend=["x", "y"])


# --- ranges --------------------------------------------------------------------


def make_ranges() -> Figure:
    return team_charts.ranges(
        "Cost: estimate and actual (USD)",
        [("alpha", 5.0, 9.0, 7.5), ("beta", 10.0, 20.0, 25.0)],
        "USD",
    )


def test_ranges_draws_the_title_unit_and_labels_in_the_order_given() -> None:
    fig = make_ranges()
    (ax,) = fig.axes
    assert ax.get_title() == "Cost: estimate and actual (USD)"
    assert ax.get_xlabel() == "USD"
    assert labels_top_to_bottom(fig) == ["alpha", "beta"]


def test_ranges_draws_a_bar_from_the_low_to_the_high_of_each_estimate() -> None:
    (ax,) = make_ranges().axes
    assert segments_by_label(ax) == {"alpha": [(5.0, 4.0)], "beta": [(10.0, 10.0)]}


def dot_positions(ax: Axes) -> list[tuple[float, float]]:
    """Every marker drawn as a line point or as a scatter point, as (x, y)."""
    points = [
        (float(x), float(y))
        for line in ax.lines
        if line.get_marker() not in (None, "None", "", " ")
        for x, y in zip(line.get_xdata(), line.get_ydata(), strict=True)
    ]
    for collection in ax.collections:
        points += [(float(x), float(y)) for x, y in collection.get_offsets()]
    return points


def test_ranges_marks_the_actual_of_each_row_with_a_dot_on_its_row() -> None:
    (ax,) = make_ranges().axes
    ticks = dict(zip((t.get_text() for t in ax.get_yticklabels()), ax.get_yticks(), strict=True))
    dots = sorted(dot_positions(ax))
    assert [x for x, _ in dots] == [7.5, 25.0]
    on_row = dict(dots)
    assert on_row[7.5] == pytest.approx(ticks["alpha"])
    assert on_row[25.0] == pytest.approx(ticks["beta"])


def test_ranges_has_a_legend_of_the_estimate_range_and_the_actual() -> None:
    assert sorted(legend_texts(make_ranges())) == ["actual", "estimate range"]


def test_ranges_sizes_the_figure_to_the_number_of_labels() -> None:
    fig = make_ranges()
    assert tuple(fig.get_size_inches()) == pytest.approx((8, 1.2 + 0.35 * 2))


# --- trends (ADR-44: the code metrics over the runs) -----------------------------------------

LABELS = ["alpha", "beta", "gamma"]
PANELS = [
    (
        "Code lines",
        "lines",
        [
            ("src", "src", False, [10.0, 12.0, 15.0]),
            ("scripts", "scripts", False, [None, 3.0, 4.0]),
        ],
    ),
    ("Statements", "count", [("src", "src", False, [100.0, 110.0, 120.0])]),
]


def line_values(ax: Axes) -> dict[str, list[float]]:
    """Per legend label, the y data of the line (NaN where the value was a gap)."""
    return {str(line.get_label()): [float(y) for y in line.get_ydata()] for line in ax.lines}


def test_trends_returns_a_figure_with_one_axes_per_panel_titled_in_order() -> None:
    fig = team_charts.trends("Code metrics", LABELS, PANELS)

    assert isinstance(fig, Figure)
    assert [ax.get_title() for ax in fig.axes] == ["Code lines", "Statements"]
    assert [ax.get_ylabel() for ax in fig.axes] == ["lines", "count"]


def test_trends_draws_a_line_per_label_with_its_values() -> None:
    fig = team_charts.trends("Code metrics", LABELS, PANELS)

    first, second = fig.axes
    assert line_values(first)["src"] == [10.0, 12.0, 15.0]
    assert line_values(second) == {"src": [100.0, 110.0, 120.0]}


def test_trends_leaves_a_gap_where_the_value_is_none() -> None:
    fig = team_charts.trends("Code metrics", LABELS, PANELS)

    values = line_values(fig.axes[0])["scripts"]
    assert math.isnan(values[0])
    assert values[1:] == [3.0, 4.0]


def test_trends_has_one_x_position_per_label_and_names_them() -> None:
    fig = team_charts.trends("Code metrics", LABELS, PANELS)
    fig.canvas.draw()

    for ax in fig.axes:
        assert list(ax.lines[0].get_xdata()) == [0, 1, 2]
    shown = [text.get_text() for text in fig.axes[-1].get_xticklabels()]
    assert shown == LABELS


def test_trends_has_the_title_and_a_legend_of_the_lines() -> None:
    fig = team_charts.trends("Code metrics", LABELS, PANELS)

    assert fig.get_suptitle() == "Code metrics"
    legend = fig.axes[0].get_legend()
    assert legend is not None
    assert sorted(text.get_text() for text in legend.get_texts()) == ["scripts", "src"]


def test_trends_does_not_raise_for_one_run() -> None:
    panels = [("Code lines", "lines", [("src", "src", False, [7.0])])]
    fig = team_charts.trends("Code metrics", ["only"], panels)

    (ax,) = fig.axes
    assert line_values(ax) == {"src": [7.0]}


def test_trends_keeps_a_panel_with_no_line_with_a_no_data_text_and_no_legend() -> None:
    panels = [
        ("Code lines", "lines", [("src", "src", False, [10.0, 12.0, 15.0])]),
        ("Coverage", "percent", []),
    ]

    fig = team_charts.trends("Code metrics", LABELS, panels)

    full, empty = fig.axes
    assert empty.get_title() == "Coverage"
    assert empty.get_ylabel() == "percent"
    assert empty.get_legend() is None
    assert [text.get_text() for text in empty.texts] == ["no data yet"]
    assert full.get_legend() is not None
    assert list(full.texts) == []


MANY = 82


def many_runs_figure() -> Figure:
    labels = [f"change-{n}" for n in range(MANY)]
    panels = [("Code lines", "lines", [("src", "src", False, [float(n) for n in range(MANY)])])]
    fig = team_charts.trends("Code metrics", labels, panels)
    fig.canvas.draw()
    return fig


def test_trends_labels_exactly_20_major_ticks_of_82_runs_with_the_first_and_newest() -> None:
    # Guard for code review F-05: the count is a literal, not the constant under test.
    ax = many_runs_figure().axes[-1]

    named = {
        int(tick): text.get_text()
        for tick, text in zip(ax.get_xticks(), ax.get_xticklabels(), strict=True)
        if text.get_text()
    }
    assert len(named) == 20
    assert named[0] == "change-0"
    assert named[MANY - 1] == f"change-{MANY - 1}"


def test_trends_spaces_the_labelled_ticks_of_82_runs_evenly() -> None:
    ax = many_runs_figure().axes[-1]

    ticks = sorted(
        int(t) for t, x in zip(ax.get_xticks(), ax.get_xticklabels(), strict=True) if x.get_text()
    )
    gaps = [b - a for a, b in pairwise(ticks)]
    assert len(ticks) == 20
    assert max(gaps) - min(gaps) <= 1


def test_trends_gives_every_one_of_82_runs_a_minor_tick() -> None:
    ax = many_runs_figure().axes[-1]

    assert sorted(int(t) for t in ax.xaxis.get_minorticklocs()) == list(range(MANY))


def test_trends_titles_the_x_axis_change_oldest_first() -> None:
    fig = team_charts.trends("Code metrics", LABELS, PANELS)

    assert fig.axes[-1].get_xlabel() == "change, oldest first"


def test_trends_colours_a_line_by_its_group_in_first_seen_order_and_dashes_by_its_flag() -> None:
    # The groups are not the labels' first words, so a reading of the label fails.
    values = [1.0, 2.0, 3.0]
    panels = [
        (
            "A",
            "u",
            [("x one", "g-src", False, values), ("y one", "g-tests", False, values)],
        ),
        (
            "B",
            "u",
            [("z two", "g-scripts", True, values), ("y two", "g-tests", True, values)],
        ),
        (
            "C",
            "u",
            [("x three", "g-src", False, values), ("x four", "g-src", True, values)],
        ),
    ]

    fig = team_charts.trends("Code metrics", LABELS, panels)

    colours = {
        str(line.get_label()): (str(line.get_color()), line.get_linestyle())
        for ax in fig.axes
        for line in ax.lines
    }
    assert colours["x one"][0] == colours["x three"][0] == colours["x four"][0]
    assert colours["y one"][0] == colours["y two"][0]
    assert [colours[k][0] for k in ("x one", "y one", "z two")] == ["C0", "C1", "C2"]
    dashed = {label for label, (_, style) in colours.items() if style == "--"}
    assert dashed == {"z two", "y two", "x four"}


def test_trends_colours_the_lines_of_a_group_alike_across_panels() -> None:
    panels = [
        (
            "A",
            "u",
            [
                ("src mean", "src", False, [1.0, 2.0, 3.0]),
                ("tests mean", "tests", False, [1.0, 2.0, 3.0]),
            ],
        ),
        (
            "B",
            "u",
            [
                ("scripts max", "scripts", True, [1.0, 2.0, 3.0]),
                ("tests max", "tests", True, [1.0, 2.0, 3.0]),
            ],
        ),
        (
            "C",
            "u",
            [
                ("src statements", "src", False, [1.0, 2.0, 3.0]),
                ("src branches", "src", True, [1.0, 2.0, 3.0]),
            ],
        ),
    ]

    fig = team_charts.trends("Code metrics", LABELS, panels)

    colours = {
        str(line.get_label()): (str(line.get_color()), line.get_linestyle())
        for ax in fig.axes
        for line in ax.lines
    }
    assert colours["src mean"][0] == colours["src statements"][0] == colours["src branches"][0]
    assert colours["tests mean"][0] == colours["tests max"][0]
    assert [colours[k][0] for k in ("src mean", "tests mean", "scripts max")] == [
        "C0",
        "C1",
        "C2",
    ]
    dashed = {label for label, (_, style) in colours.items() if style == "--"}
    assert dashed == {"scripts max", "tests max", "src branches"}


def test_trends_draws_no_y_ticks_in_a_panel_with_no_line() -> None:
    panels = [
        ("Code lines", "lines", [("src", "src", False, [10.0, 12.0, 15.0])]),
        ("Coverage", "percent", []),
    ]

    fig = team_charts.trends("Code metrics", LABELS, panels)

    full, empty = fig.axes
    assert len(full.get_yticks()) > 0
    assert len(empty.get_yticks()) == 0
    assert empty.get_title() == "Coverage"
    assert [text.get_text() for text in empty.texts] == ["no data yet"]


def test_trends_of_no_runs_draws_four_no_data_panels_and_writes_nothing_to_stderr(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Guard for code review F-06: it covers the empty-record case of the notebook.
    fig = team_charts.trends("Code metrics", [], metrics_analysis.code_metric_panels([]))
    fig.canvas.draw()

    assert len(fig.axes) == 4
    assert all([t.get_text() for t in ax.texts] == ["no data yet"] for ax in fig.axes)
    assert capsys.readouterr().err == ""


# --- no rows (H1: a copy's estimates list is empty until its first archive) ----------


def test_bars_of_no_rows_draw_an_empty_chart_with_its_title() -> None:
    # Boundary guard: passes today, since the chart code loops over its rows.
    fig = team_charts.bars("Cost", [], "USD")
    (ax,) = fig.axes
    assert ax.get_title() == "Cost"
    assert widths(ax) == {}


def test_ranges_of_no_rows_draw_an_empty_chart_with_its_title() -> None:
    # Boundary guard: passes today, since the chart code loops over its rows.
    fig = team_charts.ranges("Estimates", [], "USD")
    (ax,) = fig.axes
    assert ax.get_title() == "Estimates"
    assert list(ax.get_yticklabels()) == []
