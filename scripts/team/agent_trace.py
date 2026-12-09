"""The ``trajectory`` and ``sample`` actions of ``agent_costs.py`` (the performance review).

``agent_costs.py`` imports this module; it is not a command of its own. ``trajectory`` prints
one line per tool call of an agent run or of a stretch of a Lead session; ``sample`` lists the
roles to review with the runs to read, and the Lead's costliest stretches.
"""

import argparse
import sys

from team_lib import csvfile, kpi_records, ledger, pricing, role_kpis, sampler, times, transcripts
from team_lib.harvest import read_rules
from team_lib.trajectory import condense


def trajectory_action(args: argparse.Namespace) -> int:
    """Print or write the condensed run or stretch; return the exit status."""
    project = transcripts.project_dir(args.repo, args.home)
    if args.run_id:
        try:
            known = {row["run_id"] for row in ledger.read_ledger(args.ledger)}
        except (OSError, ValueError) as error:
            print(f"cannot read the ledger: {error}")
            return 3
        if args.run_id not in known:
            print(f"trajectory: no run {args.run_id}", file=sys.stderr)
            return 2
    name = args.run_id or args.session
    path = transcripts.transcript_of(project, name)
    if not path.exists():
        print(f"trajectory: the transcript of {name} is gone", file=sys.stderr)
        return 3
    start, end = (None, None) if args.run_id else (args.start, args.end)
    text = "\n".join(condense(path, start, end)) + "\n"
    if args.out:
        try:
            args.out.write_text(text, encoding="utf-8")
        except OSError as error:
            print(f"cannot write {args.out}: {error}")
            return 3
    else:
        print(text, end="")
    return 0


def sample_action(args: argparse.Namespace) -> int:
    """Print the roles to review, their picked runs, and the Lead's stretches."""
    try:
        rows = ledger.read_ledger(args.ledger)
        stamps = csvfile.read_rows(args.agent_times, times.AGENT_TIMES_HEADER)
        boxes = kpi_records.read_time_boxes(args.kpis)
        prices = pricing.load_prices(args.prices)
        rules = read_rules(args.profile, caller="sample")
    except (OSError, ValueError) as error:
        print(f"cannot read the records for the sample: {error}")
        return 3
    # A retro's own runs are never picked (D6).
    runs = [
        row
        for row in rows
        if row["date"] >= args.since and not sampler.RETRO.fullmatch(row["change"])
    ]
    found = sampler.subjects(runs, args.since)
    if not found:
        print(f"sample: no role ran in 4 or more changes since {args.since}")
    minutes = {row["run_id"]: row["minutes"] for row in stamps}
    changes = {row["run_id"]: row["change"] for row in runs}
    for role in role_kpis.order(set(found), boxes):
        costs = sampler.run_costs(runs, role)
        print(f"### {role}")
        for run, why in sampler.picks(runs, stamps, role, boxes):
            print(f"{run} {why} {changes[run]} {costs[run]:.2f} {minutes.get(run, '-')}")
        print()
    project = transcripts.project_dir(args.repo, args.home)
    print("### lead")
    for s in sampler.lead_stretches(project, args.since, prices=prices, rules=rules):
        shown = "-" if s.cost is None else f"{s.cost:.2f}"
        span = f"{s.start.isoformat()} {s.end.isoformat()}"
        print(f"{s.session} {span} {s.change} {s.phase} {shown}")
    return 0
