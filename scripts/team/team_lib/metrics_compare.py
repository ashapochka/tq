"""The comparison ``code_metrics.py record`` prints (ADR-44, design D5)."""

from collections.abc import Sequence

from .metrics_record import MetricsRow

# label, row attribute, decimals (0: a whole number), whether the change is shown
_COLUMNS = (
    ("files", "files", 0, True),
    ("functions", "functions", 0, True),
    ("code lines", "code", 0, True),
    ("cc mean", "cc_mean", 2, True),
    ("cc max", "cc_max", 0, True),
    ("mi mean", "mi_mean", 2, True),
    ("statements", "statements", 0, True),
    ("branches", "branches", 0, True),
    ("branch %", "branch_percent", 1, False),
)


def _cell(now: float | None, before: float | None, decimals: int, show_change: bool) -> str:
    if now is None:
        return "-"
    text = f"{now:.{decimals}f}"
    if before is None or not show_change:
        return text
    if decimals == 0:
        change = int(now) - int(before)
        return f"{text} ({change:+d})" if change else f"{text} (0)"
    # Round both numbers first: the difference of the figures as shown.
    difference = round(round(now, decimals) - round(before, decimals), decimals)
    return f"{text} ({difference:+.{decimals}f})"


def _line(row: MetricsRow, before: MetricsRow | None) -> list[str]:
    cells = [row.area]
    for _, attribute, decimals, show_change in _COLUMNS:
        previous = getattr(before, attribute) if before is not None else None
        cells.append(_cell(getattr(row, attribute), previous, decimals, show_change))
    return cells


def _first_line(current: Sequence[MetricsRow], previous: Sequence[MetricsRow]) -> str:
    now = current[0]
    text = f"Code metrics of {now.change} at {now.commit[:7]}"
    if now.tree_changes == "yes":
        text += " with uncommitted changes"
    if not previous:
        return f"{text}, the first rows of the record:"
    return f"{text}, against {previous[0].change} at {previous[0].commit[:7]}:"


def format_comparison(current: Sequence[MetricsRow], previous: Sequence[MetricsRow]) -> str:
    """The first line and the table of the current rows, each with its change since ``previous``.

    ``current`` is not empty; the lines are joined by newlines, with none at the end.
    """
    before = {row.area: row for row in previous}
    table = [["area", *(label for label, *_ in _COLUMNS)]]
    table += [_line(row, before.get(row.area)) for row in current]
    widths = [max(len(line[i]) for line in table) for i in range(len(table[0]))]
    lines = [
        "  ".join(
            [line[0].ljust(widths[0])]
            + [cell.rjust(width) for cell, width in zip(line[1:], widths[1:], strict=True)]
        )
        for line in table
    ]
    return "\n".join([_first_line(current, previous), *lines])
