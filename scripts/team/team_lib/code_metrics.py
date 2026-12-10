"""Measure the code: radon's figures per area (ADR-44).

radon runs as a module of the interpreter that runs this script, with the repository root as
the working directory; its JSON is parsed, its text never compared. The coverage counts are
read in ``metrics_coverage``, the shared plumbing is in ``metrics_tools``.
"""

import json
import statistics
import sys
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import metrics_tools
from .metrics_coverage import in_area


@dataclass(frozen=True)
class AreaFigures:
    """What radon reports for one area."""

    files: int
    functions: int
    lines: int
    code: int
    logical: int
    comments: int
    multiline_strings: int
    blank: int
    cc_mean: float | None
    cc_max: int | None
    mi_mean: float | None
    mi_min: float | None


def _radon_report(root: Path, report: str, areas: Sequence[str]) -> dict[str, Any]:
    text = metrics_tools.run_tool(
        "radon", [sys.executable, "-m", "radon", report, "-j", *areas], root
    )
    parsed: dict[str, Any] = json.loads(text)
    return parsed


def _first_error(reports: Sequence[Mapping[str, Any]]) -> str | None:
    """The first file, in path order, that radon could not parse, with its message."""
    errors = {
        path: entry["error"]
        for report in reports
        for path, entry in report.items()
        if isinstance(entry, dict) and "error" in entry
    }
    if not errors:
        return None
    path = min(errors)
    return f"{path}: {(str(errors[path]).splitlines() or [''])[0]}"


def _blocks(entries: Sequence[Mapping[str, Any]]) -> Iterator[Mapping[str, Any]]:
    """The function and method blocks of a ``cc`` report, closures included.

    radon lists a method at the top level and again in its class's ``methods``: only the
    top level is read, so that it counts once.
    """
    for entry in entries:
        if entry["type"] != "class":
            yield entry
            yield from _blocks(entry["closures"])


def _area_figures(
    area: str, raw: Mapping[str, Any], cc: Mapping[str, Any], mi: Mapping[str, Any]
) -> AreaFigures:
    raw_files = [entry for path, entry in raw.items() if in_area(path, area)]
    cc_files = [entries for path, entries in cc.items() if in_area(path, area)]
    complexities = [block["complexity"] for entries in cc_files for block in _blocks(entries)]
    indexes = [entry["mi"] for path, entry in mi.items() if in_area(path, area)]
    return AreaFigures(
        files=len(raw_files),
        functions=len(complexities),
        lines=sum(entry["loc"] for entry in raw_files),
        code=sum(entry["sloc"] for entry in raw_files),
        logical=sum(entry["lloc"] for entry in raw_files),
        comments=sum(entry["comments"] for entry in raw_files),
        multiline_strings=sum(entry["multi"] for entry in raw_files),
        blank=sum(entry["blank"] for entry in raw_files),
        cc_mean=round(statistics.mean(complexities), 2) if complexities else None,
        cc_max=max(complexities) if complexities else None,
        mi_mean=round(statistics.mean(indexes), 2) if indexes else None,
        mi_min=round(min(indexes), 2) if indexes else None,
    )


def measure_areas(root: Path, areas: Sequence[str]) -> dict[str, AreaFigures]:
    """Run radon's three reports in ``root`` and sum them per area.

    Raises:
        MetricsError: radon fails, or cannot parse a file (the first one, in path order).
    """
    raw, cc, mi = (_radon_report(root, name, areas) for name in ("raw", "cc", "mi"))
    error = _first_error([raw, cc, mi])
    if error is not None:
        raise metrics_tools.MetricsError(f"radon failed: {error}")
    return {area: _area_figures(area, raw, cc, mi) for area in areas}
