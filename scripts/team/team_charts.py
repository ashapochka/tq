"""Charts for the team notebook: one helper per chart shape, the only module using matplotlib.

Every chart is a horizontal bar chart: the labels run from top to bottom in the order
given, and the value axis carries the unit. Each function returns the figure; the
notebook's inline backend shows it once at the end of the cell.
"""

from collections.abc import Sequence
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

WIDTH_INCHES = 8
BASE_HEIGHT_INCHES = 1.2
HEIGHT_PER_LABEL_INCHES = 0.35
MAX_LABEL_CHARS = 60


def _cut(label: str) -> str:
    """Cut a label over the limit to an ellipsis and its last characters (the end differs)."""
    if len(label) <= MAX_LABEL_CHARS:
        return label
    return "…" + label[-(MAX_LABEL_CHARS - 1) :]


def _canvas(title: str, labels: Sequence[str], unit: str) -> tuple[Figure, Axes]:
    """Make a figure sized to its labels, with the labels top to bottom and the axis titled."""
    height = BASE_HEIGHT_INCHES + HEIGHT_PER_LABEL_INCHES * len(labels)
    fig, ax = plt.subplots(figsize=(WIDTH_INCHES, height))
    ax.set_yticks(range(len(labels)), labels=[_cut(label) for label in labels])
    ax.invert_yaxis()
    ax.set_title(title)
    ax.set_xlabel(unit)
    return fig, ax


def _finish(fig: Figure, note: str) -> Figure:
    """Lay the figure out, leaving a strip under the chart for the note."""
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    if note:
        fig.text(0.01, 0.01, note, fontsize=7)
    return fig


def _legend(ax: Axes, handles: Sequence[Any] | None = None) -> None:
    """Put the legend outside the plot, to its right, so it never covers a bar."""
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.01, 1))


def bars(
    title: str,
    rows: Sequence[tuple[str, float]],
    unit: str,
    *,
    stacks: Sequence[tuple[str, Sequence[float]]] | None = None,
    legend: Sequence[str] | None = None,
    note: str = "",
) -> Figure:
    """Draw one bar per row, or with ``stacks`` one stacked bar per label.

    Args:
        title: The chart's title.
        rows: ``(label, value)`` pairs, drawn top to bottom; unused when ``stacks`` is given.
        unit: The value axis' label.
        stacks: ``(label, segment values)`` pairs; each holds one value per legend entry.
        legend: The name of each segment of a stacked bar.
        note: A small line under the chart.

    Raises:
        ValueError: A stack does not have one value per legend entry.
    """
    names = list(legend or [""])
    if stacks is None:
        stacks = [(label, [value]) for label, value in rows]
    for label, values in stacks:
        if len(values) != len(names):
            raise ValueError(
                f"stack '{label}' has {len(values)} values for {len(names)} legend entries"
            )
    fig, ax = _canvas(title, [label for label, _ in stacks], unit)
    left = [0.0] * len(stacks)
    for index, name in enumerate(names):
        widths = [values[index] for _, values in stacks]
        ax.barh(range(len(stacks)), widths, left=left, label=_cut(name))
        left = [start + width for start, width in zip(left, widths, strict=True)]
    if legend:
        _legend(ax)
    return _finish(fig, note)


def ranges(title: str, rows: Sequence[tuple[str, float, float, float]], unit: str) -> Figure:
    """Draw per label a bar from ``low`` to ``high`` (the estimate) and a dot at the actual.

    Args:
        title: The chart's title.
        rows: ``(label, low, high, actual)`` tuples, drawn top to bottom.
        unit: The value axis' label.
    """
    fig, ax = _canvas(title, [label for label, *_ in rows], unit)
    positions = range(len(rows))
    bar_set = ax.barh(
        positions,
        [high - low for _, low, high, _ in rows],
        left=[r[1] for r in rows],
        label="estimate range",
    )
    dots = ax.scatter(
        [actual for *_, actual in rows], positions, color="black", zorder=3, label="actual"
    )
    _legend(ax, [bar_set, dots])  # explicit, so the order does not depend on the artist types
    return _finish(fig, "")
