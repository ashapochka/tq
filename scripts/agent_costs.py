"""Track what the agent team costs, from the usage Claude Code records.

``harvest`` reads this repository's run transcripts (``~/.claude/projects/...``),
prices every API response with ``docs/team/prices.json`` and merges one row per
run and model into ``docs/team/agent-runs.csv``. Harvest at every acceptance
report: Claude Code deletes old transcripts, the ledger keeps them.

``report`` sums the ledger per agent, model and effort, for one change
(``--change``, from the ``[name]`` prefix of the run description) and/or from a
UTC date on (``--since YYYY-MM-DD``; a run is dated by its last response).
Figures are API list-price equivalents, not a bill.

``harvest`` also merges one row per subagent run into ``docs/team/work-records.csv``:
the work record the agent ended its report with, and the files it wrote.
``work`` sums the runs per backlog item and agent (``--item B-nn`` keeps the runs
naming that item): cost, tasks, findings and files.

Usage:
    uv run python scripts/agent_costs.py harvest
    uv run python scripts/agent_costs.py report [--change NAME] [--since YYYY-MM-DD] [--run ID]
    uv run python scripts/agent_costs.py work [--change NAME] [--since YYYY-MM-DD] [--item B-nn]

Exit codes: 0 done, 1 no transcript folder for this repository, 2 bad arguments,
3 the price table, the ledger or the work records cannot be read (nothing is written).
"""

import argparse
import datetime
import re
import sys
from pathlib import Path

from team_lib import csvfile, ledger, pricing, transcripts, work

ROOT = Path(__file__).resolve().parents[1]
TEAM = ROOT / "docs" / "team"


def iso_date(text: str) -> str:
    """Accept only a real ``YYYY-MM-DD`` date, because the ledger compares dates as text."""
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            raise ValueError(text)
        datetime.date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a YYYY-MM-DD date: {text}") from None
    return text


def parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("harvest", "report", "work"))
    parser.add_argument("--change", help="report one change")
    parser.add_argument("--run", help="report one run or Lead session, by its id")
    parser.add_argument("--since", type=iso_date, help="report from this UTC date on (YYYY-MM-DD)")
    parser.add_argument("--item", help="report the runs naming this backlog item")
    parser.add_argument("--repo", type=Path, default=ROOT, help=argparse.SUPPRESS)
    parser.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    parser.add_argument(
        "--ledger", type=Path, default=TEAM / "agent-runs.csv", help=argparse.SUPPRESS
    )
    parser.add_argument(
        "--records", type=Path, default=TEAM / "work-records.csv", help=argparse.SUPPRESS
    )
    parser.add_argument("--prices", type=Path, default=TEAM / "prices.json", help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def harvest(args: argparse.Namespace) -> int:
    project = transcripts.project_dir(args.repo, args.home)
    if not project.is_dir():
        print(f"no transcripts for this repository: {project} does not exist")
        return 1
    try:
        prices = pricing.load_prices(args.prices)
        existing = ledger.read_ledger(args.ledger)
        existing_records = work.read_records(args.records)
    except (OSError, ValueError) as error:
        print(f"cannot read the prices, the ledger or the work records: {error}")
        return 3
    new: list[csvfile.Row] = []
    new_records: list[csvfile.Row] = []
    unpriced: set[str] = set()
    runs = skipped = 0
    for run in transcripts.runs(project, args.repo):
        rows, missing = ledger.rows_for(run, prices)
        new += rows
        unpriced |= missing
        if run.agent != "lead":  # one session spans several changes: no work record
            new_records.append(work.row_for(run))
        runs += 1
        skipped += run.skipped
    try:
        ledger.write_ledger(args.ledger, ledger.merge(existing, new))
    except OSError as error:
        print(f"cannot write the ledger: {error}; nothing was written")
        return 3
    try:
        work.write_records(args.records, work.merge(existing_records, new_records))
    except OSError as error:
        print(
            f"cannot write the work records: {error}; "
            "the ledger was written, so run harvest again to finish"
        )
        return 3
    print(
        f"harvested {runs} runs into {len(new)} rows; skipped {skipped} unreadable lines or blocks"
    )
    if unpriced:
        print(f"no price for: {', '.join(sorted(unpriced))}")
    return 0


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
    total = (
        f"\nTotal {sum(g.cost for g in groups):.2f} over {len({r['run_id'] for r in rows})} runs"
    )
    unpriced = sum(g.unpriced for g in groups)
    if unpriced:
        total += f"; {unpriced} rows without a price"
    print(total)
    if args.run:
        project = transcripts.project_dir(args.repo, args.home)
        tokens = transcripts.first_call_tokens(transcript_of(project, args.run))
        print(
            "First call: unknown (transcript not found)."
            if tokens is None
            else f"First call: {tokens:,} tokens of context."
        )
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


def main(argv: list[str]) -> int:
    args = parse(argv)
    actions = {"harvest": harvest, "report": report, "work": work_report}
    return actions[args.action](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
