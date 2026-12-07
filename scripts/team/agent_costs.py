"""Track what the agent team costs, from the usage Claude Code records.

``harvest`` reads this repository's run transcripts (``~/.claude/projects/...``), prices every
API response with ``prices.json`` and merges one row per run and model into the cost ledger
``agent-runs.csv``. Harvest at every acceptance report: Claude Code deletes old transcripts,
the ledger keeps them.

``report`` sums the ledger per agent, model and effort, for one change (``--change``, from the
``[name]`` prefix of the run description) and/or from a UTC date on (``--since YYYY-MM-DD``; a
run is dated by its last response). Figures are API list-price equivalents, not a bill.

``harvest`` also merges one row per subagent run into ``work-records.csv``: the work record the
agent ended its report with, and the files it wrote. ``work`` sums the runs per backlog item
and agent (``--item B-nn`` keeps the runs naming that item): cost, tasks, findings and files.

``harvest`` also writes the time records ``agent-times.csv`` (one row per agent run: first to
last transcript timestamp) and ``lead-calls.csv`` (one row per Lead Bash call of a known kind),
for the analytics notebook, and rewrites ``defects.csv`` whole from the defect log
(map: defect log; id, severity, status and the change each defect escaped). The map's
``run records`` and ``team folder`` keys name the two record folders (``team_lib/records.py``).
It reads the profile too: its Scripts lines name the scripts whose Lead calls get a kind.

``kpis`` prints the KPI lines of one change for the acceptance report (targets in ``kpis.md``,
estimate in the work plan, map: work plan). G1 and G2 are ISO 8601 times with a zone; G1
defaults to the change's first test engineer start, G2 to now.

Usage (after ``uv run python scripts/team/agent_costs.py``):
    harvest
    report [--change NAME] [--since YYYY-MM-DD] [--run ID]
    work [--change NAME] [--since YYYY-MM-DD] [--item B-nn]
    kpis --change NAME --run SESSION [--g1 TIME] [--g2 TIME]
    measures [--since YYYY-MM-DD] [--session ID]

Exit codes: 0 done, 1 no transcript folder for this repository, 2 bad arguments,
3 a record cannot be read (nothing is written), or a later one cannot be written (the
earlier ones were written).
"""

import argparse
import sys
from pathlib import Path

from agent_args import hidden_paths, iso_date, read_g1_g2
from agent_kpis import kpis_action, read_defect_rows
from team_lib import lead_measures, ledger, pricing, transcripts, work
from team_lib import records as team_records
from team_lib.harvest import HarvestFiles, harvest, read_rules


def parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("harvest", "report", "work", "kpis", "measures"))
    parser.add_argument("--session", help="measures: one Lead session, by its id")
    parser.add_argument("--change", help="report one change")
    parser.add_argument("--run", help="report one run or Lead session, by its id")
    parser.add_argument("--since", type=iso_date, help="report from this UTC date on (YYYY-MM-DD)")
    parser.add_argument("--item", help="report the runs naming this backlog item")
    parser.add_argument("--g1", help="kpis: the time of G1 (ISO 8601, with a zone)")
    parser.add_argument("--g2", help="kpis: the time of G2 (default: now)")
    try:
        root = team_records.repository()
        defaults = hidden_paths()
    except ValueError as error:
        parser.error(str(error))
    parser.add_argument("--repo", type=Path, default=root, help=argparse.SUPPRESS)
    parser.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    for option, default in defaults.items():
        parser.add_argument(f"--{option}", type=Path, default=default, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    read_g1_g2(parser, args)
    if args.action == "kpis" and not (args.change and args.run):
        parser.error("kpis needs --change and --run")
    return args


def money(value: float, group: ledger.Group) -> str:
    """Format a cost; a group with no priced row shows a dash instead of a false 0.00."""
    return "-" if group.unpriced == group.rows else f"{value:.2f}"


def transcript_of(project: Path, run_id: str) -> Path:
    """Return the transcript of a subagent run or a session; a session's path may not exist."""
    for path in project.glob("*/subagents/agent-*.jsonl"):
        if path.stem == f"agent-{run_id}":
            return path
    return project / f"{run_id}.jsonl"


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
        tokens = transcripts.first_call_tokens(transcript_of(project, args.run))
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


def harvest_action(args: argparse.Namespace) -> int:
    """Run the harvest on the files the options name."""
    return harvest(
        HarvestFiles(
            repo=args.repo,
            home=args.home,
            ledger=args.ledger,
            records=args.records,
            agent_times=args.agent_times,
            lead_calls=args.lead_calls,
            prices=args.prices,
            defect_log=args.defect_log,
            defects=args.defects,
            profile=args.profile,
        ),
        read_defect_rows,
    )


def measures_action(args: argparse.Namespace) -> int:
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


def main(argv: list[str]) -> int:
    args = parse(argv)
    actions = {
        "harvest": harvest_action,
        "report": report,
        "work": work_report,
        "kpis": kpis_action,
        "measures": measures_action,
    }
    return actions[args.action](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
