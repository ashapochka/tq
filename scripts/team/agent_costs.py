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
estimate in the work plan, map: work plan). The Lead's cost is the change's part of the
session (its calls named by ``[change]`` prefixes and notice titles, as ``measures --session``
splits them: the session read alone, its calls before the first named change count to no
change), the whole session when its transcript is gone. G1 and G2 are ISO 8601 times with a
zone; G1 defaults to the change's first test engineer start, G2 to now.

``roles`` prints the per-role KPIs of one window of 10 changes of the estimates record: the
newest, or ``--window N`` windows back. Reviews come from each change's acceptance report.

``trajectory`` condenses an agent run, or a stretch of a Lead session, to one line per tool
call. ``sample`` lists the runs and the Lead stretches the performance review reads.

``bias`` prints, per window of 10 changes, how the actual cost and time fall against the
estimate ranges of the estimates record, and the correction factors the retro sets.

Usage (after ``uv run python scripts/team/agent_costs.py``):
    harvest
    report [--change NAME] [--since YYYY-MM-DD] [--run ID]
    work [--change NAME] [--since YYYY-MM-DD] [--item B-nn]
    kpis --change NAME --run SESSION [--g1 TIME] [--g2 TIME]
    measures [--since YYYY-MM-DD] [--session ID]
    roles [--window N]
    trajectory (RUN_ID | --session ID --from TIME --to TIME) [--out FILE]
    sample --since YYYY-MM-DD
    bias

Exit codes: 0 done, 1 no transcript folder for this repository, 2 bad arguments or no window,
3 a record cannot be read (nothing is written), or a later one cannot be written (the
earlier ones were written).
"""

import argparse
import sys
from pathlib import Path

from agent_args import (
    ACTIONS,
    add_trace_options,
    check_trace_options,
    hidden_paths,
    iso_date,
    read_g1_g2,
    window_back,
)
from agent_kpis import bias_action, kpis_action, measures_action, read_defect_rows, roles_action
from agent_report import report, work_report
from agent_trace import sample_action, trajectory_action
from team_lib import records as team_records
from team_lib.harvest import HarvestFiles, harvest


def parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=ACTIONS)
    parser.add_argument("--window", type=window_back, default=0, help="roles: windows back")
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
    parser.add_argument("--archive", type=Path, help=argparse.SUPPRESS)  # roles: the map's default
    for option, default in defaults.items():
        parser.add_argument(f"--{option}", type=Path, default=default, help=argparse.SUPPRESS)
    add_trace_options(parser)
    args = parser.parse_args(argv)
    read_g1_g2(parser, args)
    check_trace_options(parser, args)
    if args.action == "kpis" and not (args.change and args.run):
        parser.error("kpis needs --change and --run")
    return args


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


def main(argv: list[str]) -> int:
    args = parse(argv)
    actions = {
        "harvest": harvest_action,
        "report": report,
        "work": work_report,
        "kpis": kpis_action,
        "measures": measures_action,
        "roles": roles_action,
        "trajectory": trajectory_action,
        "sample": sample_action,
        "bias": bias_action,
    }
    return actions[args.action](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
