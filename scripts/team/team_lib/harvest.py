"""The harvest of ``agent_costs.py``: one walk over the transcripts, merged into the records.

The walk gives the cost ledger rows, the work records and the two time records, and the
profile gives the scripts whose calls the Lead call kinds name; the defect
log gives the defects record, which is rewritten whole after them. Each
transcript file is read for its run and then again for its times. Each record is merged
into its file as ``agent_costs.py``'s docstring says; a write that fails says what was
already written.
"""

import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from . import csvfile, kinds, ledger, pricing, times, transcripts, unread, work


@dataclass(frozen=True)
class HarvestFiles:
    """Where the harvest reads the transcripts and the prices, and writes the records."""

    repo: Path
    home: Path
    ledger: Path
    records: Path
    agent_times: Path
    lead_calls: Path
    prices: Path
    defect_log: Path
    defects: Path
    profile: Path


DEFECTS_HEADER = ["id", "severity", "status", "escaped"]


def read_rules(profile: Path, caller: str = "harvest") -> kinds.Rules:
    """Build the command-kind rules from the profile's Scripts section.

    A label the profile lacks is warned about once on standard error, as ``caller``,
    and leaves the kinds it serves unmatched; the harvest goes on.

    Raises:
        OSError: the profile cannot be read.
        ValueError: the profile is not text.
    """
    names = kinds.script_names(profile.read_text(encoding="utf-8"))
    for label in kinds.missing_labels(names):
        served = ", ".join(kinds.SCRIPT_LABELS[label])
        print(
            f"{caller}: warning: {profile} has no Scripts line labelled '{label}' "
            f"that names a script; its calls ({served}) get no kind",
            file=sys.stderr,
        )
    return kinds.kind_rules(names)


def timing(
    file: transcripts.TranscriptFile, rules: kinds.Rules
) -> tuple[list[csvfile.Row], list[csvfile.Row]]:
    """Return the time rows of one transcript: an agent run's, or a Lead session's calls."""
    if file.agent == "lead":
        return [], times.lead_calls(file, rules)
    row = times.agent_time(file)
    return ([row] if row else []), []


@dataclass
class Harvested:
    """What one walk over the transcripts found: the new rows of each record."""

    new: list[csvfile.Row] = field(default_factory=list)
    new_records: list[csvfile.Row] = field(default_factory=list)
    agent_rows: list[csvfile.Row] = field(default_factory=list)
    call_rows: list[csvfile.Row] = field(default_factory=list)
    unpriced: set[str] = field(default_factory=set)
    runs: int = 0
    skipped: int = 0


def collect(
    project: Path, repo: Path, prices: dict[str, pricing.ModelPrice], rules: kinds.Rules
) -> Harvested:
    """Read every transcript once for its cost, work record and time rows."""
    found = Harvested()
    for file in transcripts.files(project):
        run = transcripts.read_run(file.path, file.run_id, file.agent, file.change, repo)
        rows, missing = ledger.rows_for(run, prices)
        found.new += rows
        found.unpriced |= missing
        if run.agent != "lead":  # one session spans several changes: no work record
            found.new_records.append(work.row_for(run))
        timed_runs, timed_calls = timing(file, rules)
        found.agent_rows += timed_runs
        found.call_rows += timed_calls
        found.runs += 1
        found.skipped += run.skipped
    return found


def write_times(
    files: HarvestFiles, agent_rows: list[csvfile.Row], call_rows: list[csvfile.Row]
) -> None:
    """Write the two time records; raise OSError if either cannot be written."""
    csvfile.write_rows(files.agent_times, times.AGENT_TIMES_HEADER, agent_rows)
    csvfile.write_rows(files.lead_calls, times.LEAD_CALLS_HEADER, call_rows)


def warn_unread(project: Path) -> None:
    """Print one line for each workflow run the harvest skips and headless session it counts."""
    for path, reason in unread.unread(project):
        if reason == "workflow":
            print(f"skipped (not read): {path.relative_to(project)} is a workflow agent run")
        else:
            print(
                f"counted as a Lead session: {path.name} is a headless agent session "
                "(it has an agent-setting line)"
            )


def harvest(files: HarvestFiles, read_defects: Callable[[Path], list[csvfile.Row]]) -> int:
    """Run the harvest; return the exit status of ``agent_costs.py``.

    ``read_defects`` reads the defect log into rows of ``DEFECTS_HEADER``; it is passed in
    because this package imports only the standard library and itself.
    """
    project = transcripts.project_dir(files.repo, files.home)
    if not project.is_dir():
        print(f"no transcripts for this repository: {project} does not exist")
        return 1
    try:
        rules = read_rules(files.profile)
        prices = pricing.load_prices(files.prices)
        existing = ledger.read_ledger(files.ledger)
        existing_records = work.read_records(files.records)
        existing_times = csvfile.read_rows(files.agent_times, times.AGENT_TIMES_HEADER)
        existing_calls = csvfile.read_rows(files.lead_calls, times.LEAD_CALLS_HEADER)
        defects = read_defects(files.defect_log)
    except (OSError, ValueError) as error:
        print(
            "cannot read the profile, the prices, the ledger, the work records, "
            f"the time records or the defect log: {error}"
        )
        return 3
    found = collect(project, files.repo, prices, rules)
    try:
        ledger.write_ledger(files.ledger, ledger.merge(existing, found.new))
    except OSError as error:
        print(f"cannot write the ledger: {error}; nothing was written")
        return 3
    try:
        work.write_records(files.records, work.merge(existing_records, found.new_records))
    except OSError as error:
        print(
            f"cannot write the work records: {error}; "
            "the ledger was written, so run harvest again to finish"
        )
        return 3
    try:
        write_times(
            files,
            times.merge(existing_times, found.agent_rows, "run_id"),
            times.merge(existing_calls, found.call_rows, "call_id"),
        )
    except OSError as error:
        print(
            f"cannot write the time records: {error}; "
            "the ledger and the work records were written, so run harvest again to finish"
        )
        return 3
    try:
        csvfile.write_rows(files.defects, DEFECTS_HEADER, defects)
    except OSError as error:
        print(
            f"cannot write the defects record: {error}; the ledger, the work records "
            "and the time records were written, so run harvest again to finish"
        )
        return 3
    print(
        f"harvested {found.runs} runs into {len(found.new)} rows; "
        f"skipped {found.skipped} unreadable lines or blocks"
    )
    print(f"timed {len(found.agent_rows)} agent runs and {len(found.call_rows)} Lead calls")
    print(f"copied {len(defects)} defects into the defects record")
    warn_unread(project)
    if found.unpriced:
        print(f"no price for: {', '.join(sorted(found.unpriced))}")
    return 0
