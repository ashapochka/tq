"""The work records file ``docs/team/work-records.csv``: what each agent run said it did.

An agent ends its report with a three-line "work record" (backlog items, tasks,
findings). This module parses it, turns one run into one CSV row, merges rows
by run id like the cost ledger, and groups runs per backlog item and agent.
``work_parse`` holds the grammar of a record, ``work_report`` the report cells.
"""

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from team_lib import work_parse, work_report
from team_lib.csvfile import Row, read_rows, write_rows
from team_lib.transcripts import RunUsage

HEADER = ["run_id", "date", "change", "agent", "backlog", "tasks", "findings", "files", "record"]
HEADING = "## Work record"
NO_ITEM = "no item"


@dataclass(frozen=True)
class WorkRecord:
    """What one agent run said it did; ``status`` is yes, missing or malformed."""

    backlog: tuple[str, ...]
    tasks: tuple[str, ...]
    findings: tuple[tuple[str, str], ...]  # (id, severity)
    status: str


@dataclass(frozen=True)
class ItemGroup:
    """The runs of one agent for one backlog item ("no item" when a run names none)."""

    item: str
    agent: str
    runs: int
    cost: float  # every priced ledger row of the runs; no ledger row counts as 0
    unpriced: bool  # a ledger row of the runs has no price: the cost is shown as "-"
    tasks: tuple[str, ...]  # sorted, deduplicated
    findings: tuple[tuple[str, str], ...]  # in run order, not deduplicated
    files: int  # sum of the runs' file counts
    run_ids: tuple[str, ...]  # sorted; lets the total count a shared run once


def parse_record(report: str) -> WorkRecord:
    """Read the work record at the end of a report; never raises."""
    lines = report.rstrip().splitlines()
    if HEADING not in lines:
        return WorkRecord((), (), (), "missing")
    start = len(lines) - 1 - lines[::-1].index(HEADING)
    try:
        values = work_parse.block_values(lines[start + 1 :])
        return WorkRecord(
            backlog=work_parse.backlog(values["backlog"]),
            tasks=work_parse.tasks(values["tasks"]),
            findings=work_parse.findings(values["findings"]),
            status="yes",
        )
    except ValueError:
        return WorkRecord((), (), (), "malformed")


def row_for(run: RunUsage) -> Row:
    """Return the work record row of one run; a bad record still keeps the run's files."""
    record = parse_record(run.report)
    return {
        "run_id": run.run_id,
        "date": run.date,
        "change": run.change,
        "agent": run.agent,
        "backlog": " ".join(record.backlog),
        "tasks": " ".join(record.tasks),
        "findings": " ".join(f"{name}:{severity}" for name, severity in record.findings),
        "files": " ".join(run.files),
        "record": record.status,
    }


def read_records(path: Path) -> list[Row]:
    """Read the file like ``ledger.read_ledger``: a missing file is empty.

    Raises:
        OSError: the file exists but cannot be read.
        ValueError: the header is wrong, a row has too many or too few fields, or a
            value is not in its stored form (for example after a hand edit). The
            message names the file and line, and nothing is rewritten.
    """
    rows = read_rows(path, HEADER)
    for number, row in enumerate(rows, start=2):
        try:
            work_parse.check_row(row)
        except ValueError:
            raise ValueError(f"{path}: line {number} has a value that is not valid") from None
    return rows


def write_records(path: Path, rows: list[Row]) -> None:
    """Write the file with its header, replacing it only once it is complete."""
    write_rows(path, HEADER, rows)


def merge(existing: list[Row], new: list[Row]) -> list[Row]:
    """Replace existing rows by ``run_id``, keep the others, sort by date and run id."""
    merged = {r["run_id"]: r for r in existing}
    merged.update({r["run_id"]: r for r in new})
    return sorted(merged.values(), key=lambda r: (r["date"], r["run_id"]))


def _group(item: str, agent: str, runs: list[Row], ledger_rows: list[Row]) -> ItemGroup:
    run_ids = {r["run_id"] for r in runs}
    cost, unpriced = work_report.cost_of(run_ids, ledger_rows)
    return ItemGroup(
        item=item,
        agent=agent,
        runs=len(runs),
        cost=cost,
        unpriced=unpriced,
        tasks=tuple(sorted({task for r in runs for task in r["tasks"].split()})),
        findings=tuple(
            (name, severity)
            for r in runs
            for name, severity in (f.split(":") for f in r["findings"].split())
        ),
        files=sum(len(r["files"].split()) for r in runs),
        run_ids=tuple(sorted(run_ids)),
    )


def by_item(records: list[Row], ledger_rows: list[Row]) -> list[ItemGroup]:
    """Group runs per backlog item and agent, ordered by item then agent; a run naming
    no backlog item (whatever its record status) goes under "no item"."""
    groups: dict[tuple[str, str], list[Row]] = defaultdict(list)
    for record in records:
        for item in dict.fromkeys(record["backlog"].split() or [NO_ITEM]):
            groups[(item, record["agent"])].append(record)
    order = sorted(groups, key=lambda key: (key[0] == NO_ITEM, *key))
    return [_group(item, agent, groups[(item, agent)], ledger_rows) for item, agent in order]


def table_lines(records: list[Row], ledger_rows: list[Row], item: str | None) -> list[str]:
    """Return the report table and its total line for ``records``, already filtered.

    With ``item`` only that item's rows are shown; the total covers every given run once.
    """
    lines = [
        "| Item | Agent | Runs | Cost | Tasks | Findings | Files |",
        "|---|---|---|---|---|---|---|",
    ]
    for g in [g for g in by_item(records, ledger_rows) if not item or g.item == item]:
        cells = [g.item, g.agent, g.runs, work_report.cost_cell(g.cost, g.unpriced)]
        cells += [", ".join(g.tasks) or "-", work_report.findings_cell(g.findings), g.files]
        lines.append("| " + " | ".join(str(c) for c in cells) + " |")
    return [*lines, work_report.total_line(records, ledger_rows)]
