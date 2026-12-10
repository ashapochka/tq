"""Backfill the code metrics record from git history (ADR-44, design D4).

One row per area and archived change, measured on the tree of the commit that archived the
change, without coverage.
"""

import re
import tarfile
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from . import code_metrics, metrics_record, metrics_tools
from .metrics_record import TIME_FORMAT, MetricsRow, RunStamp

DATE_PREFIX = re.compile(r"^\d{4}-\d{2}-\d{2}-")


@dataclass(frozen=True)
class ArchivedChange:
    """An archived change: its name, the commit that added its folder, and that commit's time."""

    name: str
    commit: str
    time: str


def _git(root: Path, *arguments: str) -> str:
    return metrics_tools.run_tool("git", ["git", *arguments], root)


def archived_changes(root: Path, archive_dir: str) -> list[ArchivedChange]:
    """The folders under ``root/archive_dir`` in name order, each with its first adding commit.

    A file there is not a change, nor is a folder git has no commit for; both are left out.

    Raises:
        MetricsError: git fails.
    """
    changes = []
    for folder in sorted((root / archive_dir).iterdir()):
        if not folder.is_dir():
            continue
        log = _git(
            root, "log", "--diff-filter=A", "--reverse", "--format=%H %cI", "--", str(folder)
        )
        if log.strip():
            commit, stamp = log.splitlines()[0].split()
            when = datetime.fromisoformat(stamp).astimezone(UTC)
            name = DATE_PREFIX.sub("", folder.name)
            changes.append(ArchivedChange(name, commit, when.strftime(TIME_FORMAT)))
    return changes


def _rows_at(root: Path, change: ArchivedChange, areas: Sequence[str]) -> list[MetricsRow]:
    """Measure the areas present in the tree of the change's commit."""
    listing = _git(root, "ls-tree", "--name-only", change.commit, "--", *areas)
    present = [area for area in areas if area in listing.splitlines()]
    if not present:  # `git archive` with no path would export the whole tree
        return []
    python, radon, _ = metrics_tools.tool_versions()
    stamp = RunStamp(change.time, change.name, "backfill", change.commit, "no", python, radon, "")
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder) / "tree"
        tree.mkdir()
        archive = Path(folder) / "tree.tar"
        _git(root, "archive", "--format=tar", "-o", str(archive), change.commit, "--", *present)
        with tarfile.open(archive) as tar:
            # The data filter exists from Python 3.11.4 (the floor is 3.11); 3.14 has it by default.
            tar.extraction_filter = getattr(tarfile, "data_filter", None)
            tar.extractall(tree)
        figures = code_metrics.measure_areas(tree, present)
    return [metrics_record.make_row(stamp, area, figures[area], None) for area in present]


def backfill(
    root: Path, record: Path, areas: Sequence[str], archive_dir: str
) -> tuple[int, int, int]:
    """Add the rows of the archived changes the record has no row of its name for.

    Returns:
        ``(changes measured now, changes already in the record, rows written)``; a change
        with no area at its commit is not counted; the record is rewritten sorted by time.

    Raises:
        MetricsError: git or radon fails.
        OSError, ValueError: the record cannot be read or written.
    """
    old = metrics_record.read_rows(record)
    known = {row.change for row in old}
    changes = archived_changes(root, archive_dir)
    todo = [change for change in changes if change.name not in known]
    measured = [_rows_at(root, change, areas) for change in todo]
    new = [row for rows in measured for row in rows]
    metrics_record.write_rows(record, sorted([*old, *new], key=lambda row: row.time))
    return sum(1 for rows in measured if rows), len(changes) - len(todo), len(new)
