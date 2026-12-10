"""Read coverage.py's counts per area for the code metrics (ADR-44, design D1 and D6).

``coverage json`` runs as a module of the interpreter that runs this script, with the
repository root as the working directory; its JSON is parsed.
"""

import json
import sys
import tempfile
import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import metrics_tools

DEFAULT_DATA_FILE = ".coverage"
ADVICE = "run the gate command first, or give --no-coverage"
PARTIAL_ADVICE = "run the full gate command (without --changed) first, or give --no-coverage"


@dataclass(frozen=True)
class CoverageCounts:
    """What coverage.py counts for one area."""

    statements: int
    statements_covered: int
    branches: int
    branches_covered: int


def in_area(path: str, area: str) -> bool:
    """Whether ``path`` (relative to the repository root, with ``/``) lies under ``area``."""
    return path.startswith(f"{area}/")


def data_file(root: Path) -> str:
    """The ``data_file`` of ``[tool.coverage.run]`` in the root's pyproject, as it is written."""
    pyproject = root / "pyproject.toml"
    if not pyproject.is_file():
        return DEFAULT_DATA_FILE
    try:
        settings = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        raise metrics_tools.MetricsError(f"pyproject.toml: {error}") from None
    run = settings.get("tool", {}).get("coverage", {}).get("run", {})
    return str(run.get("data_file", DEFAULT_DATA_FILE))


def _counts(files: Mapping[str, Any], areas: Sequence[str]) -> dict[str, CoverageCounts]:
    """The sums per area, for the areas the report lists a file of."""
    counts = {}
    for area in areas:
        summaries = [file["summary"] for path, file in files.items() if in_area(path, area)]
        if summaries:
            counts[area] = CoverageCounts(
                statements=sum(s["num_statements"] for s in summaries),
                statements_covered=sum(s["covered_lines"] for s in summaries),
                branches=sum(s["num_branches"] for s in summaries),
                branches_covered=sum(s["covered_branches"] for s in summaries),
            )
    return counts


def _shown(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _older_than(data: Path, root: Path, sources: Sequence[Path]) -> str | None:
    """The newest source that is newer than the data file, or None."""
    taken = data.stat().st_mtime
    newer = [path for path in sources if path.stat().st_mtime > taken]
    if not newer:
        return None
    return _shown(max(newer, key=lambda path: path.stat().st_mtime), root)


def _unmeasured(
    root: Path,
    sources: Sequence[Path],
    files: Mapping[str, Any],
    missing_areas: Sequence[str],
) -> str | None:
    """The first, in sorted order, of the files and the areas the data does not measure."""
    left_out = [_shown(path, root) for path in sources if _shown(path, root) not in files]
    left_out += [f"the area {area}" for area in missing_areas]
    return min(left_out) if left_out else None


def read_coverage(
    root: Path, areas: Sequence[str], recorded: Sequence[str] = ()
) -> dict[str, CoverageCounts]:
    """Sum coverage.py's counts per area, for the areas its report measures only.

    Args:
        root: The repository root.
        areas: The areas the run measures.
        recorded: The areas whose previous row in the record has coverage counts; one of
            them that the report does not measure at all makes the data partial.

    Raises:
        MetricsError: no data file, the data is older than a measured file, the data does
            not measure a file or a recorded area, ``coverage json`` fails, or the
            pyproject cannot be read.
    """
    name = data_file(root)
    data = root / name
    if not data.is_file():
        raise metrics_tools.MetricsError(f"no coverage data ({name}); {ADVICE}")
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "coverage.json"
        # --fail-under=0: the project's own floor must not turn a partial run into an error.
        # --data-file: the file checked here, whatever COVERAGE_FILE says.
        command = [
            sys.executable,
            *("-m", "coverage", "json", "--fail-under=0", "-q", f"--data-file={data}"),
            *("-o", str(out)),
        ]
        metrics_tools.run_tool("coverage", command, root)
        files: dict[str, Any] = json.loads(out.read_text(encoding="utf-8"))["files"]
    counts = _counts(files, areas)
    sources = sorted(path for area in counts for path in (root / area).rglob("*.py"))
    newest = _older_than(data, root, sources)
    if newest is not None:
        raise metrics_tools.MetricsError(
            f"the coverage data ({name}) is older than {newest}; {ADVICE}"
        )
    missing_areas = [area for area in recorded if area in areas and area not in counts]
    unmeasured = _unmeasured(root, sources, files, missing_areas)
    if unmeasured is not None:
        raise metrics_tools.MetricsError(
            f"the coverage data ({name}) is partial: it does not measure {unmeasured}; "
            f"{PARTIAL_ADVICE}"
        )
    return counts
