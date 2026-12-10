"""The KPI side of ``agent_costs.py``: the ``kpis``, ``measures``, ``roles`` and ``bias`` actions.

It also reads the defect log's rows.

``agent_costs.py`` imports this module; it is not a command of its own.
"""

import argparse
import datetime
import sys
from pathlib import Path

from team_lib import (
    csvfile,
    kpi_records,
    kpis,
    lead_measures,
    ledger,
    pricing,
    review_counts,
    role_kpis,
    times,
    transcripts,
    work,
)
from team_lib.defect_log import parse_defects
from team_lib.estimate_bias import WINDOW, bias_lines
from team_lib.estimates import DATE_PREFIX, Estimate, read_estimates
from team_lib.harvest import DEFECTS_HEADER, read_rules
from team_lib.records import map_path, repository


def read_defect_rows(path: Path) -> list[csvfile.Row]:
    """Read the defect log into rows of ``DEFECTS_HEADER``; a missing field is empty."""
    defects = parse_defects(path.read_text(encoding="utf-8"))
    return [
        {
            "id": d.id,
            "severity": d.severity,
            "status": d.status,
            "escaped": DATE_PREFIX.sub("", d.fields.get("escaped", "")),
        }
        for d in defects
    ]


def _read_records(
    args: argparse.Namespace, estimates: list[Estimate], *, work_rows: bool = False
) -> kpis.Records:
    """Read the records of the KPIs; a missing file is an error, not an empty record.

    The work records are read only for ``work_rows`` (the ``roles`` action).
    """
    paths = [args.ledger, args.agent_times, args.lead_calls, args.defects]
    for path in [*paths, *([args.records] if work_rows else [])]:
        if not path.exists():
            raise FileNotFoundError(f"{path} does not exist")
    return kpis.Records(
        estimates,
        _undated(ledger.read_ledger(args.ledger)),
        _undated(csvfile.read_rows(args.agent_times, times.AGENT_TIMES_HEADER)),
        csvfile.read_rows(args.lead_calls, times.LEAD_CALLS_HEADER),
        csvfile.read_rows(args.defects, DEFECTS_HEADER),
        _undated(csvfile.read_rows(args.records, work.HEADER)) if work_rows else [],
    )


def _undated(rows: list[csvfile.Row]) -> list[csvfile.Row]:
    """Name each row's change as the estimates record does, without its archive date."""
    return [{**row, "change": DATE_PREFIX.sub("", row["change"])} for row in rows]


def _minutes(args: argparse.Namespace, records: kpis.Records) -> int | None:
    """Minutes from G1 to G2; G1 defaults to the first start of the change's test engineer."""
    g1: datetime.datetime | None = args.g1
    starts = [
        row["start"]
        for row in records.times
        if row["change"] == args.change and row["agent"] == "test-engineer"
    ]
    if g1 is None and starts:
        g1 = datetime.datetime.fromisoformat(min(starts))
    if g1 is None:
        return None
    g2: datetime.datetime = args.g2 or datetime.datetime.now(datetime.UTC)
    if g1 > g2:
        print(f"kpis: G1 {g1.isoformat()} is after G2 {g2.isoformat()}", file=sys.stderr)
        raise SystemExit(2)
    return round((g2 - g1).total_seconds() / 60)


def _shown(path: Path) -> Path:
    """Return ``path`` relative to the repository when it is inside it, else as given."""
    root = repository()
    if path.is_relative_to(root):
        return path.relative_to(root)
    return path


def kpis_action(args: argparse.Namespace) -> int:
    """Print the KPI lines of one change; return the exit status of ``agent_costs.py``."""
    try:
        targets = kpi_records.read_targets(args.kpis)
        boxes = kpi_records.read_time_boxes(args.kpis)
        estimate = kpi_records.plan_estimate(args.plan, args.change)
        records = _read_records(args, [])
        minutes = _minutes(args, records)
        prices = pricing.load_prices(args.prices)
        rules = read_rules(args.profile, caller="kpis")
    except (OSError, ValueError) as error:
        print(f"cannot read the records for the KPIs: {error}")
        return 3
    whole = sum(kpis.cost(row) for row in ledger.select(records.runs, None, None, args.run))
    project = transcripts.project_dir(args.repo, args.home)
    own = lead_measures.change_cost(project, args.run, args.change, prices, rules)
    print(f"KPIs of {args.change} (targets: {_shown(args.kpis)})")
    if own is None:
        print(
            f"Lead: ${whole:.2f}, the whole session {args.run[:8]} (its transcript was not found)"
        )
        session = whole
    else:
        session, unpriced, change_rows = own
        note = ""
        if not change_rows:
            note = (
                f"; the session never names {args.change}: check the change name, "
                "or give the session that worked on it with --run"
            )
        elif unpriced:
            rows = "1 phase row" if unpriced == 1 else f"{unpriced} phase rows"
            note = f"; {rows} with an unpriced response counted as $0"
        print(
            f"Lead: ${session:.2f}, this change's part of session {args.run[:8]} "
            f"(${whole:.2f} in all){note}"
        )
    lines = kpis.change_lines(records, args.change, targets, boxes, estimate, minutes, session)
    print("\n".join(lines))
    return 0


def measures_action(args: argparse.Namespace) -> int:
    """Print the Lead's measures from the session transcripts; return the exit status."""
    try:
        prices = pricing.load_prices(args.prices)
    except (OSError, ValueError) as error:
        print(f"cannot read the prices: {error}")
        return 3
    try:
        rules = read_rules(args.profile, caller="measures")
    except (OSError, ValueError) as error:
        print(f"cannot read the profile: {error}")
        return 3
    project = transcripts.project_dir(args.repo, args.home)
    return lead_measures.print_report(project, args.since, args.session, prices, rules)


def roles_action(args: argparse.Namespace) -> int:
    """Print the per-role KPI table of one window; return the exit status."""
    try:
        targets = kpi_records.read_agent_kpis(args.kpis)
        boxes = kpi_records.read_time_boxes(args.kpis)
        estimates = read_estimates(args.estimates)
        records = _read_records(args, estimates, work_rows=True)
        archive = args.archive or repository() / map_path("archived changes")
        reviews = review_counts.read_reviews(archive, estimates)
    except (OSError, ValueError) as error:
        print(f"cannot read the records for the roles: {error}")
        return 3
    if args.window >= len(kpis.windows(estimates, WINDOW)):
        print(f"roles: no window {args.window}", file=sys.stderr)
        return 2
    print("\n".join(role_kpis.role_table(records, targets, boxes, reviews, WINDOW, args.window)))
    return 0


def bias_action(args: argparse.Namespace) -> int:
    """Print the estimate bias table of the estimates record; return the exit status."""
    try:
        estimates = read_estimates(args.estimates)
    except (OSError, ValueError) as error:
        print(f"cannot read the estimates record: {error}")
        return 3
    print(
        f"Estimate bias of the estimates record ({_shown(args.estimates)}), "
        f"windows of {WINDOW} changes, oldest first"
    )
    print()
    print("\n".join(bias_lines(estimates)))
    return 0
