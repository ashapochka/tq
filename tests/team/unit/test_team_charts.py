"""Tests of the chart helper (D9): the returned figures are read, never compared as images."""

import re
from collections.abc import Iterator

import matplotlib.pyplot as plt
import pytest
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import team_charts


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
