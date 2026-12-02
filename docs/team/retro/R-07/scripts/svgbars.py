# ruff: noqa: E501 -- R-07's one-off analysis scripts, kept as the record of how its charts were made; B-114 rebuilds them as notebooks
"""Plain-Python SVG horizontal bar charts (no dependency), for the R-07 time analysis."""

from html import escape
from pathlib import Path

PALETTE = ["#2f6db3", "#d9822b", "#3a9a5b", "#b5453a", "#7d5ba6", "#8c6d1f", "#2a9d8f", "#6c757d"]


def bar_chart(
    path: Path,
    title: str,
    rows: list[tuple[str, float]],
    unit: str,
    note: str = "",
    stacks: list[tuple[str, list[float]]] | None = None,
    legend: list[str] | None = None,
) -> None:
    """Write a horizontal bar chart.

    rows: (label, value) pairs, drawn top to bottom. With ``stacks`` instead, each row is
    (label, [values per segment]) and ``legend`` names the segments.
    """
    data = stacks if stacks is not None else [(label, [value]) for label, value in rows]
    width, label_w, bar_w, row_h, top = 900, 300, 470, 24, 56
    height = top + row_h * len(data) + (40 if legend else 16) + (18 if note else 0)
    peak = max((sum(v) for _, v in data), default=1) or 1
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="DejaVu Sans, Arial, sans-serif" font-size="13">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="16" y="26" font-size="17" font-weight="bold" fill="#1a1a1a">{escape(title)}</text>',
    ]
    if note:
        out.append(f'<text x="16" y="44" font-size="12" fill="#555">{escape(note)}</text>')
    for i, (label, values) in enumerate(data):
        y = top + i * row_h
        out.append(
            f'<text x="{label_w - 8}" y="{y + 16}" text-anchor="end" fill="#1a1a1a">{escape(label)}</text>'
        )
        x = label_w
        for j, value in enumerate(values):
            w = bar_w * value / peak
            if w > 0:
                colour = PALETTE[j % len(PALETTE)] if stacks is not None else PALETTE[0]
                out.append(
                    f'<rect x="{x:.1f}" y="{y + 4}" width="{w:.1f}" height="{row_h - 8}" fill="{colour}"/>'
                )
            x += w
        out.append(
            f'<text x="{x + 6:.1f}" y="{y + 16}" fill="#333">{sum(values):.1f} {escape(unit)}</text>'
        )
    if legend:
        y = top + row_h * len(data) + 14
        x = label_w
        for j, name in enumerate(legend):
            out.append(
                f'<rect x="{x}" y="{y}" width="12" height="12" fill="{PALETTE[j % len(PALETTE)]}"/>'
            )
            out.append(f'<text x="{x + 16}" y="{y + 11}" fill="#333">{escape(name)}</text>')
            x += 22 + 8 * len(name)
    out.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out))
