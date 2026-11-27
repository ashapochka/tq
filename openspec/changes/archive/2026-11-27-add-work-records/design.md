# Design

## The work record (skill `work-record`)

A core skill (ADR-17: no project facts, no tools), about 25 lines. The agent ends its
final report with:

```
## Work record
- backlog: B-19, B-31
- tasks: 2.1, 2.2
- findings: F-01 major, F-02 minor, F-03 minor
```

- `backlog`: the IDs the Lead gave in the prompt, copied as given; `none` if it gave none.
- `tasks`: the task IDs of the change's task list the run worked on; `none` for a
  checker that reviews the whole change.
- `findings`: each finding the run raised, with its severity (the `findings-format`
  IDs and severities); a maker's `test-dispute` and `spec-doubt` count as findings;
  `none` if there are none.
- Exactly these three lines, last in the report. Nothing else goes in the block.

Parser hardening (prompt audit F-01, F-04 and its "seen in passing", during apply):

- Inside the block, blank lines and lines that are only a code fence (a line starting
  with three backticks) are ignored, so a record written in a fence or with a blank line
  after the heading still reads as `yes`.
- A value of `none` is recognised in any case (`None`, `NONE`).
- A finding must be `<id> <severity>`: the id is letters, digits and dashes, starting with
  a letter (so `F-01`, `F1`, `D-07`, never `F-01:`), and the severity is `blocker`,
  `major` or `minor`. Anything else makes the record `malformed`, so the `work` report
  can never meet a finding it cannot split or count.
- Code review F-02: a backlog item must be letters, a dash and digits (`B-30`), and a
  task one or more numbers joined by dots (`4.1`, `2`); anything else (`B-30.`, `1.1
  (partly)`, `B-19 and B-31`) makes the record `malformed`, so a value can never be split
  into false items or filed under a wrong one.
- Code review F-01: `read_records` checks values as `ledger.read_ledger` does: every
  `backlog`, `tasks` and `findings` token in the stored form (`F-01:major`), and `record`
  one of `yes`, `missing`, `malformed`; otherwise ValueError naming the file and line, so a
  hand edit gives `work` exit 3, not a traceback. Harvest reads the file first, so it
  refuses too, and writes nothing.
- Known limit: `files` is space-separated, so a repository path containing a space counts
  as two files. No tracked path has one today.

Files written are deliberately not in the record: harvest reads them from the
transcript.

## Reading the transcript (`transcripts.py`)

Checked on real subagent transcripts on 2026-11-27:

- A background run ends with a `SubagentHandback` tool call whose `input.message` is
  the final report. A run without one ends with assistant text blocks.
- Write, Edit and NotebookEdit calls carry `input.file_path` (absolute).

`RunUsage` gains two fields:

- `report: str`: the message of the last `SubagentHandback` call; if there is none, the
  last assistant text block; `""` if neither.
- `files: tuple[str, ...]`: the `file_path` of every Write, Edit and NotebookEdit call,
  normalised (`..` resolved, code review F-08), made relative to the repository,
  deduplicated and sorted. Paths outside the repository (the scratchpad, memory) are left
  out. Only the last handback and the last text are kept while reading, not every text
  block (code review F-09). The harvest message counts "unreadable lines or blocks"
  (F-07).

Signatures (corrected during apply, test engineer F-01): `read_run(path, run_id, agent,
change, repo: Path)` and `runs(project: Path, repo: Path)`, with `repo` required in both
(plainer than a default); `harvest` passes `args.repo`, and the existing calls in the
tests are updated. The Lead's session rows get both fields too but are not written as
work records (see below). An unreadable tool block (no `input`, a non-dict `input`, a
non-string `file_path`, a handback without `message`) is skipped and counted in
`skipped`; the response's token usage is still counted, because the usage itself is
readable (test engineer F-02).

## The work records file (`team_lib/work.py`)

`docs/team/work-records.csv`, header:

```
run_id,date,change,agent,backlog,tasks,findings,files,record
```

- One row per subagent run (Lead sessions are left out: one session spans changes).
- `backlog`, `tasks`, `files`: values separated by a space. `findings`: `F-01:major F-02:minor`.
- `record`: `yes` when the report ended with a well-formed record, `missing` when it
  had none, `malformed` when the block was there but a line was missing or unknown. A
  missing or malformed record still gets its row, with the files, and empty `backlog`,
  `tasks` and `findings`: a malformed block is not trusted in part (test engineer F-03).
- Merged by `run_id` like the ledger: a later harvest replaces a run's row, rows whose
  transcript is gone are kept, sorted by date and run id.

Public interface (docstrings are part of the contract):

```python
@dataclass(frozen=True)
class WorkRecord:
    """What one agent run said it did; ``status`` is yes, missing or malformed."""

    backlog: tuple[str, ...]
    tasks: tuple[str, ...]
    findings: tuple[tuple[str, str], ...]  # (id, severity)
    status: str


def parse_record(report: str) -> WorkRecord:
    """Read the work record at the end of a report; never raises."""


def row_for(run: RunUsage) -> Row: ...
def read_records(path: Path) -> list[Row]:
    """Like ``ledger.read_ledger``: missing file is empty; a wrong header or row raises ValueError."""


def write_records(path: Path, rows: list[Row]) -> None: ...
def merge(existing: list[Row], new: list[Row]) -> list[Row]: ...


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


def table_lines(records: list[Row], ledger_rows: list[Row], item: str | None) -> list[str]:
    """Return the report table and its total line (moved here during apply)."""


def by_item(records: list[Row], ledger_rows: list[Row]) -> list[ItemGroup]:
    """Group runs per backlog item and agent, ordered by item then agent; a run naming
    no backlog item (whatever its record status) goes under "no item"."""
```

`ItemGroup`'s fields, the "no item" label and the malformed-record rule were settled
during apply (test engineer F-01 to F-03).

Reading and writing a CSV with a fixed header, atomically, is now done for two files.
That second use justifies moving the shared part of `ledger.read_ledger` and
`ledger.write_ledger` into `team_lib/csvfile.py` (`read_rows(path, header)`,
`write_rows(path, header, rows)`); each module keeps its own row checks.

## The report (`agent_costs.py work`)

```
uv run python scripts/agent_costs.py work [--change NAME] [--since YYYY-MM-DD] [--item B-nn]
```

```
Agent work, change add-work-records (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-30 | code-reviewer | 2 | 1.80 | - | 5 (2 major, 3 minor) | 0 |
| B-30 | software-engineer | 3 | 0.40 | 1.2, 2.2 | - | 4 |
| no item | qa-engineer | 1 | 0.10 | - | - | 2 |

Total 2.30 over 6 runs; 1 run without a record
```

- Cost per row is the sum of the ledger rows of those runs; a run in several items is
  counted in each row, and once in the total. A row or total with any unpriced ledger row
  shows `-`, as `report` does, never a false 0.00 (code review, seen in passing).
- A CSV header error names the expected header (code review, seen in passing).
- The footer's "without a record" counts runs whose `record` is not `yes`; "no item"
  also holds runs with a record that names no item (for example `backlog: none`).
- `--item` keeps only the runs whose record names that item.
- Exit codes as for `report`: 3 when the ledger or the records cannot be read.

Settled during apply (test engineer F-01 to F-05 of group 3):

- The records path is a hidden option `--records`, default `docs/team/work-records.csv`,
  like `--ledger`; harvest writes it, `work` reads it.
- The header's scope parts are `change X`, `since D` and `item B`, in that order, joined
  by ", "; with no filter, "all runs". `--change` and `--since` filter the record rows'
  `change` and `date`; the ledger is read for costs only.
- An empty Tasks or Findings cell is `-`. Findings is `N (a blocker, b major, c minor)`,
  naming only the severities present, in that order. (The example's `0` above is `-`.)
- Footer: `Total {cost:.2f} over {N} runs` as `report` prints it, with
  `; {n} run(s) without a record` appended only when n is above 0 (`run` for 1, `runs`
  otherwise).
- `--item B` shows only the B rows: a kept run that also names other items is not shown
  under them, and the total covers the kept runs.

`agent_costs.py` is 134 lines; the `work` command adds about 40. If it would pass 200,
the report formatting moves to `team_lib/work.py`.

## Lifecycle, roster, docs

- `change-lifecycle`, "Starting agents": give every agent the backlog IDs its run serves
  (the task group's, or the change's for a checker).
- G2 "Team cost": add the output of `work --change <name>` after the harvest.
- Retro step 2: read `work --since <date>` beside the cost report.
- Roster Skills table: `work-record` for every agent. Each agent file: the skill in
  `skills:` and one line in its report section: "End with a work record (`work-record`)."
- `STRUCTURE.md`: the new file in the Kinds of record table and under Team;
  `docs/team/profile.md` Scripts: the `work` report.

## Package tree and layers

```
scripts/
  agent_costs.py          command line: harvest, report, work
  team_lib/
    transcripts.py        reads transcripts (usage, final report, files written)
    pricing.py            unchanged
    csvfile.py            NEW: fixed-header CSV read and atomic write
    ledger.py             cost rows (uses csvfile)
    work.py               NEW: records, rows, the file, grouping per item, the report table
    work_parse.py         NEW: the record grammar and the stored-form check (split from work.py during apply)
    work_report.py        NEW: the report cells, costs and the total line (split from work.py during apply)
```

Dependencies point from `agent_costs.py` into `team_lib`, and inside `team_lib` from
`ledger` and `work` to `transcripts`, `pricing` and `csvfile`, and from `work` to
`work_parse` and `work_report`, which use only `csvfile` (the split was forced by the
200-line limit after the review fixes, corrected during apply); nothing imports
`agent_costs.py`. No product code changes.

## Test strategy

- **Unit** (`tests/unit/`): all of this change's tests.
  - `test_work_records.py`: `parse_record` on a well-formed record, a missing one, a
    malformed one (missing line, unknown key, block not last), `none` values; rows,
    merge, read and write (wrong header, short row); `by_item` grouping, the shared-run
    total and `--item`.
  - `test_agent_costs.py`: transcripts with a `SubagentHandback`, with text only, with
    Write and Edit calls inside and outside the repository; harvest writes both files;
    the `work` command's table and exit codes.
  - `test_team_docs.py`: every agent lists `work-record` in its skills and the roster
    Skills table says so.
- **Behavior and end-to-end**: none; `tq` does not change, and the scripts are covered
  by unit tests that run the command's `main`.
- Gates as everywhere: ruff (`--no-cache`), mypy strict on `scripts/`, 100% branch
  coverage of `scripts/` (ADR-18), every module under 200 lines.

## ADR candidates

None. The record format is a skill, like `findings-format`; reading transcripts for the
team's records is already ADR-15's decision.
