"""The ``report`` and ``work`` actions of ``agent_costs.py``: the cost ledger and work records.

``agent_costs.py`` imports this module; it is not a command of its own.
"""

import argparse

from team_lib import ledger, transcripts, work
from team_lib.ledger import Group


def money(value: float, group: Group) -> str:
    """Format a cost; a group with no priced row shows a dash instead of a false 0.00."""
    return "-" if group.unpriced == group.rows else f"{value:.2f}"


def report(args: argparse.Namespace) -> int:
    try:
        rows = ledger.select(ledger.read_ledger(args.ledger), args.change, args.since, args.run)
    except (OSError, ValueError) as error:
        print(f"cannot read the ledger: {error}")
        return 3
    scope = [f"change {args.change}"] if args.change else []
    if args.since:
        scope.append(f"since {args.since}")
    if args.run:
        scope.append(f"run {args.run}")
    print(f"Agent cost, {', '.join(scope) or 'all runs'} (USD, API list-price equivalent)\n")
    print("| Agent | Model | Effort | Runs | Tokens | Cost | Per run |")
    print("|---|---|---|---|---|---|---|")
    groups = ledger.summarize(rows)
    for g in groups:
        cells = (
            g.agent,
            g.model,
            g.effort,
            g.runs,
            f"{g.tokens:,}",
            money(g.cost, g),
            money(g.cost / g.runs, g),
        )
        print("| " + " | ".join(str(c) for c in cells) + " |")
    runs = len({r["run_id"] for r in rows})
    total = f"\nTotal {sum(g.cost for g in groups):.2f} over {runs} runs"
    unpriced = sum(g.unpriced for g in groups)
    if unpriced:
        total += f"; {unpriced} rows without a price"
    print(total)
    if args.run:
        project = transcripts.project_dir(args.repo, args.home)
        tokens = transcripts.first_call_tokens(transcripts.transcript_of(project, args.run))
        if tokens is None:
            print("First call: unknown (transcript not found).")
        else:
            print(f"First call: {tokens:,} tokens of context.")
    return 0


def work_report(args: argparse.Namespace) -> int:
    try:
        records = work.read_records(args.records)
        ledger_rows = ledger.read_ledger(args.ledger)
    except (OSError, ValueError) as error:
        print(f"cannot read the ledger or the work records: {error}")
        return 3
    kept = [
        r
        for r in records
        if (not args.change or r["change"] == args.change)
        and (not args.since or r["date"] >= args.since)
        and (not args.item or args.item in r["backlog"].split())
    ]
    scope = [f"change {args.change}"] if args.change else []
    scope += [f"since {args.since}"] if args.since else []
    scope += [f"item {args.item}"] if args.item else []
    print(f"Agent work, {', '.join(scope) or 'all runs'} (USD, API list-price equivalent)\n")
    print("\n".join(work.table_lines(kept, ledger_rows, args.item)))
    return 0
