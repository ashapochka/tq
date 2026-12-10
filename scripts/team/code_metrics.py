"""Measure the code and keep the figures in a record (ADR-44).

Usage: ``uv run python scripts/team/code_metrics.py record [--change NAME] [--no-coverage]``
or ``... backfill``

``record`` measures the working tree: one row per metric area (the map's key ``metric
areas``) with radon's figures and, from the coverage data of the last gate run, coverage's
counts. It appends the rows to the code metrics record and prints the comparison with the
previous run; a rerun of a change replaces that change's earlier rows. ``backfill`` adds one
row per archived change, measured on the commit that archived it, without coverage (it takes
minutes). ``--change`` and ``--no-coverage`` belong to ``record``. The hidden options
``--repo``, ``--record`` and ``--now`` name the repository, the record and the run's time, so
that a test fixes them.

Exit status: 0 done; 1 a refusal (one line on standard error, the record untouched); 2 an
argument error or a map that cannot be read.
"""

import argparse
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from team_lib import (
    code_metrics,
    metrics_backfill,
    metrics_coverage,
    metrics_record,
    metrics_tools,
    records,
    repo_map,
)
from team_lib.metrics_compare import format_comparison
from team_lib.metrics_record import TIME_FORMAT, MetricsRow, RunStamp

ACTIONS_HELP = (
    "record: measure the working tree and print the comparison; "
    "backfill: one row per archived change from git history (takes minutes)"
)
RECORD_NAME = "code-metrics.csv"
AREAS_KEY = "metric areas"
ARCHIVE_KEY = "archived changes"
DEFAULT_CHANGE = "adhoc"


def utc_time(text: str) -> str:
    """Accept a ``YYYY-MM-DDTHH:MM:SSZ`` time; a ``ValueError`` becomes a usage error."""
    datetime.strptime(text, TIME_FORMAT)  # the Z is read as text; only the shape matters
    return text


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="code_metrics.py", description="Measure the code.")
    parser.add_argument("action", choices=("record", "backfill"), help=ACTIONS_HELP)
    parser.add_argument(
        "--change",
        help=f"record: the change the rows are named after (default: {DEFAULT_CHANGE})",
    )
    parser.add_argument("--no-coverage", action="store_true", help="record: leave coverage out")
    parser.add_argument("--repo", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--record", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--now", type=utc_time, help=argparse.SUPPRESS)
    return parser


def _git(root: Path, *arguments: str) -> str:
    return metrics_tools.run_tool("git", ["git", *arguments], root).strip()


def _previous_run(old: Sequence[MetricsRow], time: str) -> list[MetricsRow]:
    """The rows of the last run before ``time``: those of its time and change."""
    earlier = [row for row in old if row.time < time]
    if not earlier:
        return []
    last = earlier[-1]
    return [row for row in earlier if (row.time, row.change) == (last.time, last.change)]


def _shown(record: Path, root: Path) -> str:
    return record.relative_to(root).as_posix() if record.is_relative_to(root) else str(record)


def _rows(count: int) -> str:
    return f"{count} row" if count == 1 else f"{count} rows"


def record_run(
    root: Path, record: Path, areas: Sequence[str], change: str, now: str, with_coverage: bool
) -> None:
    """Measure ``areas``, write the rows to ``record`` and print the comparison.

    The earlier ``record`` rows of ``change`` (never of ``adhoc``) are replaced.

    Raises:
        MetricsError: a refusal of the design's D6.
        OSError, ValueError: the record cannot be read or written.
    """
    if not areas:
        raise metrics_tools.MetricsError(f"the map names no metric areas (key: {AREAS_KEY})")
    rows = metrics_record.read_rows(record, _shown(record, root))
    old = sorted(rows, key=lambda row: row.time)
    kept = [
        row
        for row in old
        if change == DEFAULT_CHANGE or (row.source, row.change) != ("record", change)
    ]
    previous = _previous_run(kept, now)
    present = [area for area in areas if (root / area).is_dir()]
    if not present:
        raise metrics_tools.MetricsError(f"none of the metric areas exists (key: {AREAS_KEY})")
    recorded = [row.area for row in previous if row.statements is not None]
    counts = metrics_coverage.read_coverage(root, present, recorded) if with_coverage else {}
    figures = code_metrics.measure_areas(root, present)
    changed = _git(root, "status", "--porcelain", "--untracked-files=all", "--", *present)
    python, radon, coverage = metrics_tools.tool_versions()
    stamp = RunStamp(
        time=now,
        change=change,
        source="record",
        commit=_git(root, "rev-parse", "HEAD"),
        tree_changes="yes" if changed else "no",
        python=python,
        radon=radon,
        coverage=coverage,
    )
    new = [metrics_record.make_row(stamp, a, figures[a], counts.get(a)) for a in present]
    metrics_record.write_rows(record, sorted([*kept, *new], key=lambda row: row.time))
    print(format_comparison(new, previous))
    if len(kept) == len(old):
        print(f"Wrote {_rows(len(new))} to {_shown(record, root)}.")
    else:
        replaced = _rows(len(old) - len(kept))
        print(f"Replaced {replaced} of {change} with {_rows(len(new))} in {_shown(record, root)}.")


def backfill_run(root: Path, record: Path, areas: Sequence[str], archive_dir: str) -> None:
    """Backfill ``record`` from the archived changes and print the counts.

    Raises:
        MetricsError: a refusal of the design's D6.
        OSError, ValueError: the record cannot be read or written.
    """
    if not areas:
        raise metrics_tools.MetricsError(f"the map names no metric areas (key: {AREAS_KEY})")
    measured, skipped, rows = metrics_backfill.backfill(root, record, areas, archive_dir)
    changes = "1 archived change" if measured == 1 else f"{measured} archived changes"
    print(
        f"Backfilled {changes} ({skipped} already in the record): "
        f"{_rows(rows)} written to {_shown(record, root)}."
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command; return the exit status."""
    parser = _parser()
    args = parser.parse_args(argv)
    if args.action == "backfill" and args.change is not None:
        parser.error("--change belongs to record, not to backfill")
    if args.action == "backfill" and args.no_coverage:
        parser.error("--no-coverage belongs to record, not to backfill")
    try:
        root = args.repo or records.repository()
        map_file = root / repo_map.MAP_PATH
        areas = [area.rstrip("/") for area in repo_map.read_keys(map_file).get(AREAS_KEY, ())]
        record = args.record or records.path(RECORD_NAME)
        # Only backfill reads the archive's path; record has none to look up.
        archive_dir = (
            records.map_path(ARCHIVE_KEY, map_file) if args.action == "backfill" else Path()
        )
    except ValueError as error:
        parser.error(str(error))
    now = args.now or datetime.now(UTC).strftime(TIME_FORMAT)
    try:
        if args.action == "record":
            record_run(
                root, record, areas, args.change or DEFAULT_CHANGE, now, not args.no_coverage
            )
        else:
            backfill_run(root, record, areas, archive_dir.as_posix())
    except (metrics_tools.MetricsError, OSError, ValueError) as error:
        print(f"code_metrics: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
