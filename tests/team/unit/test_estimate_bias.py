"""Unit tests of ``team_lib.estimate_bias``: the spread, the correction and the bias table."""

import pytest

from team_lib.estimate_bias import WINDOW, Spread, bias_lines, correction, spread
from team_lib.estimates import Estimate


def est(
    change: str = "c",
    cost: float | None = None,
    cost_range: tuple[float, float] | None = None,
    minutes: int | None = None,
    minutes_range: tuple[int, int] | None = None,
) -> Estimate:
    return Estimate(
        change=change,
        archived="2026-12-01",
        size=None,
        groups=None,
        files=None,
        cost_low=cost_range[0] if cost_range else None,
        cost_high=cost_range[1] if cost_range else None,
        cost=cost,
        minutes_low=minutes_range[0] if minutes_range else None,
        minutes_high=minutes_range[1] if minutes_range else None,
        minutes=minutes,
    )


def cost_row(actual: float | None, low: float = 8, high: float = 12) -> Estimate:
    return est(cost=actual, cost_range=(low, high))


def test_the_window_is_eight_changes() -> None:
    assert WINDOW == 8


def test_spread_counts_a_row_with_a_zero_range_but_gives_it_no_ratio() -> None:
    cost = spread([cost_row(5, 0, 0), cost_row(10)], "cost")
    assert (cost.below, cost.inside, cost.above) == (0, 1, 1)
    assert cost.ratio == pytest.approx(1.0)
    row = est(minutes=5, minutes_range=(0, 0))
    minutes = spread([row], "minutes")
    assert (minutes.below, minutes.inside, minutes.above) == (0, 0, 1)
    assert minutes.ratio is None


def test_spread_counts_below_inside_and_above_with_inclusive_bounds() -> None:
    window = [cost_row(7.9), cost_row(8), cost_row(10), cost_row(12), cost_row(12.1), cost_row(30)]
    result = spread(window, "cost")
    assert (result.below, result.inside, result.above) == (1, 3, 2)


def test_spread_is_a_frozen_value() -> None:
    result = Spread(below=1, inside=2, above=3, ratio=None)
    with pytest.raises(AttributeError):
        result.below = 5  # type: ignore[misc]  # frozen dataclass: the assignment must fail


def test_spread_ratio_is_the_median_of_actual_over_the_middle_of_the_range() -> None:
    window = [cost_row(5), cost_row(10), cost_row(30)]  # ratios 0.5, 1.0, 3.0
    assert spread(window, "cost").ratio == pytest.approx(1.0)
    even = [cost_row(5), cost_row(10)]  # 0.5, 1.0
    assert spread(even, "cost").ratio == pytest.approx(0.75)


def test_spread_leaves_out_rows_without_an_estimate_or_an_actual() -> None:
    window = [
        cost_row(5),
        est(cost=50.0),  # no range
        est(cost_range=(8, 12)),  # no actual
        est(),
    ]
    result = spread(window, "cost")
    assert (result.below, result.inside, result.above) == (1, 0, 0)
    assert result.ratio == pytest.approx(0.5)


def test_spread_with_no_counting_row_has_no_ratio() -> None:
    result = spread([est(cost=3.0), est(cost_range=(1, 2))], "cost")
    assert result == Spread(below=0, inside=0, above=0, ratio=None)
    assert spread([], "minutes") == Spread(below=0, inside=0, above=0, ratio=None)


def test_spread_of_minutes_reads_the_minutes_fields() -> None:
    window = [
        est(minutes=30, minutes_range=(40, 60)),
        est(minutes=50, minutes_range=(40, 60)),
        est(minutes=90, minutes_range=(40, 60)),
        est(cost=1.0, cost_range=(100, 200)),
    ]
    result = spread(window, "minutes")
    assert (result.below, result.inside, result.above) == (1, 1, 1)
    assert result.ratio == pytest.approx(1.0)


def test_correction_with_both_below_is_the_larger() -> None:
    assert correction([0.66, 0.62]) == 0.66
    assert correction([0.5, 0.7]) == 0.7


def test_correction_with_both_above_is_the_smaller() -> None:
    assert correction([1.5, 1.4]) == 1.4
    assert correction([1.3, 2.0]) == 1.3


def test_correction_looks_only_at_the_last_two() -> None:
    assert correction([1.0, 0.5, 0.6]) == 0.6
    assert correction([None, 1.4, 1.5]) == 1.4


def test_correction_of_a_mixed_pair_is_none() -> None:
    assert correction([0.5, 1.5]) is None
    assert correction([1.5, 0.5]) is None
    assert correction([0.97, 1.10]) is None


def test_correction_at_exactly_the_limits_is_none() -> None:
    assert correction([0.80, 0.5]) is None
    assert correction([0.5, 0.80]) is None
    assert correction([1.25, 1.5]) is None
    assert correction([1.5, 1.25]) is None


def test_correction_just_inside_the_limits_gives_a_factor() -> None:
    assert correction([0.79, 0.5]) == 0.79
    assert correction([1.26, 2.0]) == 1.26


def test_correction_compares_the_ratio_rounded_to_two_decimals() -> None:
    assert correction([0.7996, 0.6]) is None
    assert correction([0.7949, 0.6]) == pytest.approx(0.7949)
    assert correction([1.2549, 1.5]) is None
    assert correction([0.6, 0.7996]) is None
    assert correction([1.5, 1.2549]) is None


def test_correction_with_fewer_than_two_ratios_is_none() -> None:
    assert correction([]) is None
    assert correction([0.5]) is None


def test_correction_with_a_none_among_the_last_two_is_none() -> None:
    assert correction([0.5, None]) is None
    assert correction([None, 0.5]) is None
    assert correction([0.5, 0.5, None]) is None


LEGEND = (
    "Ratio: the median of the actual over the middle of its estimate's range, among the "
    "window's changes with both. Below, inside and above: the actual against the range."
)
HEAD = [
    "| Changes | Cost below | Cost inside | Cost above | Cost ratio "
    "| Time below | Time inside | Time above | Time ratio |",
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
]


def both(cost: float | None, minutes: int | None) -> Estimate:
    return est(cost=cost, cost_range=(8, 12), minutes=minutes, minutes_range=(40, 60))


def test_bias_lines_for_two_windows_the_older_one_short() -> None:
    rows = [
        both(5, 100),  # alone: cost below 0.50, time above 2.00
        both(10, 50),  # cost inside 1.0, time inside 1.0
        both(14, 60),  # cost above 1.4, time inside 1.2
    ]
    assert bias_lines(rows, size=2) == [
        *HEAD,
        "| 1 | 1 | 0 | 0 | 0.50 | 0 | 0 | 1 | 2.00 |",
        "| 2-3 | 0 | 1 | 1 | 1.20 | 0 | 2 | 0 | 1.10 |",
        "",
        LEGEND,
        "",
        "Cost correction: none (the two newest windows' ratios, 0.50 and 1.20, "
        "are not both below 0.80 or both above 1.25).",
        "Time correction: none (the two newest windows' ratios, 2.00 and 1.10, "
        "are not both below 0.80 or both above 1.25).",
    ]


def test_bias_lines_default_size_is_the_window_of_eight() -> None:
    rows = [both(10, 50) for _ in range(9)]
    table = bias_lines(rows)[2:4]
    assert [line.split(" | ")[0] for line in table] == ["| 1", "| 2-9"]


def test_bias_lines_for_a_correction_with_both_below() -> None:
    rows = [both(6.6, None), both(6.2, None)]
    assert bias_lines(rows, size=1) == [
        *HEAD,
        "| 1 | 1 | 0 | 0 | 0.66 | 0 | 0 | 0 | - |",
        "| 2 | 1 | 0 | 0 | 0.62 | 0 | 0 | 0 | - |",
        "",
        LEGEND,
        "",
        "Cost correction: x0.66 (the two newest windows' ratios, 0.66 and 0.62, "
        "are both below 0.80).",
        "Time correction: none (fewer than two windows have a ratio).",
    ]


def test_bias_lines_for_a_correction_with_both_above() -> None:
    rows = [both(15, 50), both(14, 50)]
    lines = bias_lines(rows, size=1)
    assert lines[-2] == (
        "Cost correction: x1.40 (the two newest windows' ratios, 1.50 and 1.40, "
        "are both above 1.25)."
    )
    assert lines[-1].startswith(
        "Time correction: none (the two newest windows' ratios, 1.00 and 1.00"
    )


def test_bias_lines_for_a_time_correction() -> None:
    rows = [both(10, 20), both(10, 25)]  # time ratios 0.40 and 0.50
    lines = bias_lines(rows, size=1)
    assert lines[-1] == (
        "Time correction: x0.50 (the two newest windows' ratios, 0.40 and 0.50, "
        "are both below 0.80)."
    )


def test_bias_lines_with_a_single_window_has_fewer_than_two_ratios() -> None:
    lines = bias_lines([both(10, 50)])
    assert lines[-2] == "Cost correction: none (fewer than two windows have a ratio)."
    assert lines[-1] == "Time correction: none (fewer than two windows have a ratio)."


def test_bias_lines_with_no_rows() -> None:
    assert bias_lines([]) == [
        *HEAD,
        "",
        LEGEND,
        "",
        "Cost correction: none (fewer than two windows have a ratio).",
        "Time correction: none (fewer than two windows have a ratio).",
    ]
