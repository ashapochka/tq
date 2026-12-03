# Design: add-team-kpis

## Interview

Asked 2026-12-03, two rounds:

- **The KPIs:** the four of B-117 (turnaround, cost per change, escaped defects, QA pass
  time), plus the Lead's share of cost and time-box overruns. Not taken: findings fixed
  before G2.
- **Escapes:** a new defect-log field set by the Lead at triage, `escaped: <change>` or
  `escaped: none`; required from now on, older defects not back-filled.
- **Targets:** the quality scenarios' measures (QS-09, QS-10, QS-11), and no blocker or
  major escape a window; each KPI shows met or not met.
- **The Lead's share:** "trend for now but let's shoot for a harder number in the
  future": no target in this change; B-125 sets one later.
- **Overruns:** at most 10% of a window's agent runs over their time box.
- **Where:** the notebook (a KPI table per window, and the outliers), the retro (the table
  in its retro-log entry, one or two outlier fixes placed), and every G2.
- **The G2 line:** computed by a script, not written by hand.

## Context

- The records exist (ADR-33): the estimates record (minutes and cost against the
  estimate), the cost ledger (`agent` is `lead` for a session), the time records
  (`agent-times.csv`: `run_id,date,change,agent,start,end,minutes`; `lead-calls.csv`:
  `call_id,session,date,change,kind,start,seconds,mode`). The defect log has `severity`
  (crash, wrong, rough; `findings-format` maps them to blocker, major, minor) and `found`
  (a commit or `pre-existing`), but nothing that names the change a defect got past.
- `team_lib` imports only the standard library and itself (a fitness test in
  `tests/unit/test_notebooks.py`), so it cannot use `qa_lib.defects.parse_defects`;
  `scripts/agent_costs.py` can.
- The kind `qa pass` today covers `flow.py qa-start`, `flow.py qa-end` and any
  `qa_run.py` call: in the records most are under 2 s (`--check-defects`, `--list`), a
  `qa-start --change` pass may run 3 scenarios, and only `qa-end` runs the whole pack
  that QS-11 measures (126-150 s since ADR-32).
- The time boxes are prose in `change-lifecycle` (Starting agents): 10 minutes for a
  maker or a checker reviewing a change's diff, 20 for the rest; a retro may change them
  (L-40).
- The work plan's row of a change holds its estimate (`Cost USD` like `10-23`, `Time min`
  like `45-90`); PROPOSE step 4 writes the design's estimate there.

## Decisions

### D1 The KPI record

New `docs/team/kpis.md` (the Lead's), with an intro naming B-117, the window, where the
KPIs are shown and that `scripts/team_lib/kpi_records.py` reads its two tables, then:

```
## KPIs

| Key | KPI | Measure | Unit | Target | Grounded on |
|---|---|---|---|---|---|
| turnaround | Turnaround | changes whose minutes from G1 to G2 are at or under their estimate's upper bound | % | >= 80 | QS-09 |
| cost | Cost per change | changes whose cost is at or under their estimate's upper bound | % | >= 90 | QS-10 |
| escapes | Escaped defects | crash or wrong defects whose `escaped` names a change of the window | defects | <= 0 | the tier rules (`team-retro`): blocker and major escapes |
| qa-pack | QA pack time | the median seconds of the Lead's `qa-end` passes | s | <= 150 | QS-11 |
| qa-engineer | QA engineer time | the longest QA engineer run | min | <= 20 | QS-11 |
| lead-share | Lead's share of cost | the Lead sessions' cost on the window's days, of all cost on those days | % | - | none yet (B-125) |
| overruns | Time-box overruns | agent runs longer than their role's time box | % | <= 10 | L-40 |

## Time boxes

| Role | Minutes |
|---|---|
| test-engineer | 10 |
| software-engineer | 10 |
| devops-engineer | 10 |
| code-reviewer | 10 |
| ux-reviewer | 10 |
| prompt-auditor | 10 |
| other | 20 |
```

A section "How each is measured" follows, one bullet a KPI, stating the approximation each
carries (the assumptions of the proposal). `change-lifecycle` (Starting agents) keeps "about
twice the role's usual run" and names this table as where the figures are; a retro that
changes a box edits the table.

`scripts/team_lib/kpi_records.py`:

```python
KPI_HEADER = ["Key", "KPI", "Measure", "Unit", "Target", "Grounded on"]
BOX_HEADER = ["Role", "Minutes"]
KEYS = ("turnaround", "cost", "escapes", "qa-pack", "qa-engineer", "lead-share", "overruns")
UNITS = ("%", "s", "min", "defects")

@dataclass(frozen=True)
class Target:
    key: str
    name: str            # the KPI cell
    unit: str
    bound: str | None    # "<=" or ">=", None for a trend ("-")
    value: float | None  # None for a trend

@dataclass(frozen=True)
class PlanEstimate:
    cost_low: float
    cost_high: float
    minutes_low: int
    minutes_high: int

def read_targets(path: Path) -> list[Target]
def read_time_boxes(path: Path) -> dict[str, int]
def plan_estimate(path: Path, change: str) -> PlanEstimate | None
```

- Each reader finds its table by its header line (as `read_estimates`), skips the `|---`
  line, and stops at the first line not starting with `|`.
- `read_targets` returns the rows in order. A Target cell is `-`, or `>=` or `<=`, one
  space, and a number (`\d+(?:\.\d+)?`). It raises `ValueError` with `<path>: line <n>:
  <reason>`, the reasons: `<k> cells, expected 6`; `unknown KPI key '<key>'`; `unknown
  unit '<unit>'`; `'<cell>' is not '-' or a bound such as '<= 150'`. No table: `<path>: no
  KPI table`.
- `read_time_boxes` returns role to minutes. Reasons: `<k> cells, expected 2`;
  `'<cell>' is not a whole number of minutes`; no table: `<path>: no time-box table`;
  no `other` row: `<path>: the time-box table has no 'other' row`.
- `plan_estimate` reads every table of the work plan whose header holds `Change`, `Cost
  USD` and `Time min`, and returns the first row whose Change cell is `change`, or None.
  Cost and time cells are `<low>-<high>` (a hyphen or an en dash); another value raises
  `ValueError` with `<path>: line <n>: '<cell>' is not a range`.
- `OSError` passes through from each reader.

### D2 The escape field and the defects record

- `qa/README.md`'s defect block gains, after `found`: `- escaped: <archived change> or
  none     (from D-14 on: the change whose G2 the defect got past, or none when it was
  found in its own change's VERIFY or lies in code older than the team's lifecycle; the
  Lead sets it at triage)`. The paragraph on triage says the Lead adds it with `fixing`
  or `deferred`.
- `tests/unit/test_qa_files.py` checks: a defect numbered D-14 or later without
  `escaped` gives `<where>: a defect from D-14 on needs 'escaped: <archived change>' or
  'escaped: none' (B-117)`; a value that is neither `none` nor the name of an archived
  change (`openspec/changes/archive/<date>-<name>`) gives `<where>: 'escaped' must name an
  archived change or 'none', not '<value>'`. D-01 to D-13 are not checked.
- `change-lifecycle` VERIFY: QA's triage gives each new defect its `escaped` field too.
- `agent_costs.py harvest` also writes `docs/team/defects.csv` (option `--defects PATH`,
  hidden, default that path), header `id,severity,status,escaped`, one row per defect of
  the defect log (option `--defect-log PATH`, hidden, default `qa/DEFECTS.md` of the
  repository) in log order, parsed with `qa_lib.defects.parse_defects`; a missing field is
  an empty cell, and an `escaped` value loses a leading `YYYY-MM-DD-` (an archive folder's
  name becomes the change's name, as in the estimates record; corrected during VERIFY, the
  code review's F-02). The file is rewritten whole (the defect log is its source; no merge).
  It reads the defect log with the other inputs: a failure extends today's message to
  `cannot read the prices, the ledger, the work records, the time records or the defect
  log: <error>`, exit 3, nothing written. It writes the record after the time records; a
  failure prints `cannot write the defects record: <error>; the ledger, the work records
  and the time records were written, so run harvest again to finish`, exit 3. On success
  it prints, after the `timed ...` line: `copied <n> defects into the defects record`.
  The module docstring's harvest paragraph and exit codes name the record.

### D3 The QA pack kind

`team_lib.kinds.KIND_RULES` gains `("qa pack", _runs_script("flow.py qa-end"))` before
`qa pass`, which keeps `flow.py qa-start` and `qa_run.py`. Corrected during VERIFY (round 2): a command
wrapped in `rtk bypass ` or `rtk ` (the user's command-output wrapper) is kinded as the
command it wraps, by every rule (scripts, pytest, openspec, install, commit); before, every wrapped gate, QA and check command went unrecorded. `time_analysis.CALL_GROUPS`'s
`"QA passes and fixes runs"` becomes `("qa pass", "qa pack", "fixes")`, so the "where the
time goes" chart keeps its sums.

### D4 The window KPIs and the outliers

`scripts/team_lib/kpis.py`:

```python
@dataclass(frozen=True)
class Records:
    estimates: list[Estimate]
    runs: list[Row]      # agent-runs.csv
    times: list[Row]     # agent-times.csv
    calls: list[Row]     # lead-calls.csv
    defects: list[Row]   # defects.csv

def windows(estimates: list[Estimate], size: int) -> list[list[Estimate]]
def measure(records: Records, changes: list[Estimate], boxes: dict[str, int]) -> dict[str, float | None]
def judge(target: Target, value: float | None) -> str
def show(unit: str, value: float | None) -> str
def table(records: Records, targets: list[Target], boxes: dict[str, int], size: int) -> list[str]
def outliers(items: list[tuple[str, float]], factor: float, top: int) -> list[tuple[str, float, float]]
def outlier_tables(times: list[Row], tests: list[Row], qa: list[Row], changes: list[str], factor: float, top: int) -> list[str]
```

`scripts/team_lib/markdown.py` (corrected after the user's look at G2 and the UX review,
L-60: the notebook showed the table as raw text):

```python
class Markdown:
    """Text a notebook shows rendered as Markdown; its plain form is the same text."""
    def __init__(self, lines: list[str]) -> None   # self.text = "\n".join(lines)
    def _repr_markdown_(self) -> str               # self.text
    def __repr__(self) -> str                      # self.text
```

- `windows`: consecutive runs of `size` rows counted back from the last row, returned
  oldest first; the oldest may be shorter; no rows, no windows.
- `measure` returns one value per key of `KEYS`, None when the window has no data for it.
  Names are the changes' `change`; a run's or call's `change` must be one of them.
  - `turnaround`: of the changes with both `minutes` and `minutes_high`, the percent
    whose `minutes <= minutes_high`; None if none has both. `cost`: the same with `cost`
    and `cost_high`.
  - `escapes`: the defects rows whose `escaped` names a change and whose `severity` is
    `crash` or `wrong`, counted; None when no defects row has a non-empty `escaped` (no
    defect has been attributed yet; corrected during VERIFY, F-05).
  - `qa-pack`: the median (`statistics.median`) of the `seconds` of the calls of kind
    `qa pack` with seconds; None without one.
  - `qa-engineer`: the largest `minutes` of the `qa-engineer` rows of `times`; None
    without one.
  - `lead-share`: the ledger rows dated from the smallest to the largest `archived` of the
    changes (text comparison of `YYYY-MM-DD`, bounds included): the `lead` rows' cost as a
    percent of all rows' cost (an empty cost counts 0); None when that total is 0.
  - `overruns`: of the `times` rows, the percent whose `minutes` exceed
    `boxes.get(agent, boxes["other"])`; None without a row.
- `judge`: `trend` for a target without a bound, `no data` for None, else `met` when the
  value meets the bound (`<=` or `>=`, the bound itself included), `not met` otherwise.
- `show`: `-` for None; `%` gives `75%`, `s` gives `129 s`, `defects` gives `0 defects`
  and `1 defect` (each rounded to a whole number, Python's `:.0f`; the singular corrected
  during VERIFY, F-06), `min` gives `8.2 min` (`:.1f`).
- `target_text` (shared by the table and G2's lines; UX F-05, F-09): `trend` for a target
  without a bound; `0 defects` for `<= 0` with the unit `defects`; else `≥` for `>=` or
  `≤` for `<=`, one space, the bound with `:g`, then the unit: `%` joined (`≥ 80%`), any
  other after one space (`≤ 150 s`, `≤ 20 min`, `≤ 2 defects`).
- `table` (UX F-01, F-05 to F-07): Markdown lines without trailing spaces. With no window,
  only the header `| KPI | Target |`, `|---|---|` and one row per target. Else:
  1. the summary of the newest window: `**Newest window, changes <a>-<b>:** <m> met, <n>
     not met (<names>), <d> without data, <t> trend.`, `<names>` the not-met KPIs' names
     in the record's order joined by `, `, the bracket left out when `<n>` is 0; for a
     one-change window `changes <a>`;
  2. an empty line;
  3. the header `| KPI | Target | <heading> | ... |`, one column per window oldest first:
     the heading is the window's first and last row numbers in the estimates record
     counted from 1, `<a>-<b>`, or `<a>` for one change, followed by ` (1 change)` for a
     one-change window and ` (newest)` for the newest (both: ` (1 change, newest)`);
  4. `|---|---|` then `---:|` for each window column;
  5. one row per target in the record's order: `| <name> | <target_text> | <cell> | ...`;
     a cell is `-` for `no data`, `show(...)` alone for `trend`, `<show> ✓` for met and
     `**<show> ✗**` for not met (`88% ✓`, `**75% ✗**`);
  6. an empty line, then the legend: `✓ met, ✗ not met, - no data; trend: no target yet.
     Each column is a window of <size> changes of the estimates record, counted from 1,
     oldest first.`
- `outliers`: the median of the values above 0 (a time below the timer's resolution
  carries no signal: most tests record `0.000`; corrected during VERIFY, F-01 and the
  Lead's F-L1); when no value is above 0, `[]`. Else every item whose value is at least `factor` times the median, as `(label,
  value, value / median)`, the largest value first (a tie by label), at most `top`.
- `outlier_tables` (replaces `outlier_lines`; UX F-02 to F-04, F-09): Markdown lines,
  three parts in this order, separated by one empty line. Each part is a caption line,
  then an empty line, then its table, or `_None at <f>× the median or more._` when
  `outliers` finds none; a part with no value above 0 is its caption alone, `**<title><extra>:** no times
  recorded.` (UX rerun F-02).
  - Caption: `**<title><extra>:** median <m> <unit>, at <f>× the median or more (at most
    <top> shown).` (the bold covers the title, the extra and the colon, and the caption
    ends with a period, like the KPI summary line; UX rerun F-02).
  - Agent runs: title `Agent runs of the last <k> changes` (`<k>` the number of
    `changes`), over the `times` rows of `changes`, labelled `<agent>, <change>`; table
    `| Role | Change | Minutes | × median |`, `|---|---|---:|---:|`, rows `| <agent> |
    <change> | <v> | <r>× |`.
  - Tests: title `Tests`, `<extra>` ` (one serial run)`, over the test times record's
    `test` and `seconds`; table `| Test | File | Seconds | × median |`,
    `|---|---|---:|---:|`, rows `| <test> | `<file>` | <v> | <r>× |`: the id split at its
    first `::`; `<file>` the part before it without a leading `tests/`, in backticks;
    `<test>` the part after it without a leading `test_`, its `_` turned into spaces up to
    a `[` (a parameter suffix stays as it is). An id without `::` gives `<test>` the id as
    it is and `<file>` `-` (no backticks).
  - QA scenarios: title `QA scenarios`, over the QA times record's `id` and `seconds`;
    table `| Scenario | Title | Areas | Seconds | × median |`, `|---|---|---|---:|---:|`,
    rows `| <id> | <title> | <areas> | <v> | <r>× |` from the same row's `title` and
    `areas`, `<areas>` the record's space-separated areas joined by `, ` (UX rerun F-04).
  - `<m>` is the median `outliers` divides by; `<m>` and `<v>` are `:.1f` for minutes and
    `:.2f` for seconds, `<r>` is `:.0f`, `<f>` is `:g`. A `|` inside a text cell is
    written `\|`.

### D5 The KPIs of one change

`kpis.change_lines(records: Records, change: str, targets: list[Target], boxes: dict[str, int], estimate: PlanEstimate | None, minutes: int | None, session_cost: float) -> list[str]`
returns, for the targets in the record's order (each line starts with `- <name>: `):

- `turnaround`: `- Turnaround: 62 min from G1, estimate 45-90: met` (met when `minutes <=
  minutes_high`, else `not met`); without an estimate `- Turnaround: 62 min from G1, no
  estimate`; without minutes `- Turnaround: no G1 time; give --g1`.
- `cost`: the change's agents' cost (its ledger rows) plus `session_cost`: `- Cost per
  change: $18.40 (agents $6.10, Lead session $12.30), estimate $10-23: met`; without an
  estimate, `..., no estimate`. Estimate bounds are shown with `:g`.
- `escapes`: `- Escaped defects: counted at retros, once found`.
- `qa-pack`: `- QA pack time: 129 s, the median of 2 qa-end passes: met (≤ 150 s)`;
  none: `- QA pack time: no qa-end pass`.
- `qa-engineer`: `- QA engineer time: 8.2 min, the longest of 1 run: met (≤ 20 min)`
  (`runs` for more than one); none: `- QA engineer time: no QA engineer run`.
- `lead-share`: `- Lead's share of cost: 67% (trend)`, the session cost against the
  session plus the agents; with a target, `: met (≤ 60%)` in place of ` (trend)`; when
  both costs are 0, `- Lead's share of cost: no cost recorded`.
- `overruns`: `- Time-box overruns: 7%, 1 of 14 runs: met (≤ 10%)` (`of 1 run` for one;
  F-06), then, when any run
  is over, `; over: devops-engineer 14.1 min (box 10), ...` in run order; none: `- Time-box
  overruns: no agent run`.

The value parts use `show`, and a `not met` takes the place of `met` with the same
bracket. The name is the record's KPI cell, so the record renames a KPI everywhere.

`scripts/agent_costs.py` gains the action `kpis`:

```
uv run python scripts/agent_costs.py kpis --change NAME --run SESSION [--g1 TIME] [--g2 TIME]
```

- `--g1` and `--g2` are ISO 8601 times with a zone (`2026-12-03T10:16Z`,
  `2026-12-03T10:16:00+00:00`); a time without one, or not a time, is refused by argparse
  with `not an ISO time with a zone: <text>`, exit 2. `--g2` defaults to now. Without
  `--g1`, G1 is the smallest `start` of the change's `test-engineer` rows in the agent
  times; with neither, minutes is None. Minutes are `round((g2 - g1).total_seconds() /
  60)`. A G1 after G2 prints `--g1 <g1> is after G2 <g2>` (the texts as given) and exits 2 when
  both options are given; when either comes from its default, the resolved times are
  compared and a G1 after G2 prints `kpis: G1 <g1> is after G2 <g2>` (ISO times) to stderr
  and exits 2 (round 2 of VERIFY); a G1 equal to G2 is 0 minutes; a `start` that is
  not a time is a record that cannot be read (exit 3, below); both corrected during VERIFY
  (F-04).
- `kpis` without `--change` or `--run`: `parser.error("kpis needs --change and --run")`,
  exit 2.
- Hidden options with defaults: `--kpis` (`docs/team/kpis.md`), `--plan` (`PLAN.md`),
  `--defects` (D2), and today's `--ledger`, `--agent-times`, `--lead-calls`.
- It prints `KPIs of <change> (targets: docs/team/kpis.md)` and the lines of
  `change_lines`, the session cost being the ledger rows whose `run_id` is `--run`. A
  record that cannot be read: `cannot read the records for the KPIs: <error>`, exit 3.
  The estimates record is not read (the change has no row before CLOSE): `Records` gets
  an empty `estimates`.
- The docstring's usage and exit codes name the action.

`scripts/flow.py`'s `report` task gains `--g1 TIME` (passed through as text) and a step
`change KPIs` after `Lead session cost`: `(*COSTS, "kpis", "--change", change, "--run",
session, *(("--g1", g1) if g1 else ()))`, judged `show_all`. Its docstring's usage line
becomes `report <change> <base> [--session ID] [--g1 TIME]`.

### D6 The notebook

The Lead edits `notebooks/team-analytics.ipynb` (ADR-33 rule 1: no compound statement in
a cell):

- the intro's list gains `1. [KPIs](#KPIs)` first, the others renumbered, and names
  `defects.csv` and `kpis.md` among the records;
- the import cell adds `kpi_records` and `kpis` to the `team_lib` import;
- the load cell adds `defects = records.load("defects.csv")`, `targets =
  kpi_records.read_targets(records.path("kpis.md"))`, `boxes =
  kpi_records.read_time_boxes(records.path("kpis.md"))` and `team = kpis.Records(estimates,
  runs, times, calls, defects)`;
- a new section after the load cell: `## KPIs` (markdown: what the table shows, the
  targets' record, that a window is `WINDOW` changes and the newest column is usually the
  retro's), a code cell `markdown.Markdown(kpis.table(team, targets, boxes, WINDOW))`, a
  markdown cell `### Outliers` (B-124: what 3x the median means, that the retro places
  one or two fixes, and a link to the suite-time bars, UX F-08), and a code cell
  `markdown.Markdown(kpis.outlier_tables(times, tests, qa, list(window), 3, 5))`; the
  import cell adds `markdown` to the `team_lib` import (corrected after the UX review,
  L-60: a cell's last expression renders as Markdown, and its plain text is the same
  Markdown, which the retro copies).

`notebooks/README.md` lists the two new records and the section. The notebook is run with
the runner on the real records after the first harvest that writes `defects.csv`.

### D7 The retro and G2

- `team-retro` step 1 reads the KPI table and the outlier tables with the charts. A new
  step after step 2: review the outliers (B-124): name the largest from the outlier tables
  and the charts, find each one's cause in the records and the acceptance reports, and
  place one or two fixes as backlog items with a trigger and an estimate; a KPI not met
  is read against the acceptance reports before a fix is placed (RK-31). Step 6's
  retro-log entry holds the KPI table and the outliers reviewed with the items placed.
- `change-lifecycle`: Starting agents names the KPI record's time-box table; at G1's
  "apply" the Lead notes the time in UTC (`date -u +%Y-%m-%dT%H:%MZ`) for the report's
  `--g1`; the G2 template's Team cost section shows the `change KPIs` step's lines after
  the tables; VERIFY's triage sets `escaped` (D2).
- `docs/team/profile.md`: Paths gain `KPI record: docs/team/kpis.md` and `defects record
  (harvested): docs/team/defects.csv`; Scripts: agent costs gains `kpis --change NAME --run
  ID [--g1 TIME]`, the workflow tasks' `report` gains `[--g1 TIME]`.
- `docs/architecture/drivers.md`: QS-09, QS-10 and QS-11's measure says the KPI record
  (`docs/team/kpis.md`) holds the target and the notebook's KPI section the windows.

## Test strategy

- Unit only: team tooling, no behavior or end-to-end layer (as notebook-analytics).
- `tests/unit/team/test_kpi_records.py`: each reader on small files written in
  `tmp_path`: rows in order, `-` and both bounds, each refusal with its message and line,
  no table, the `other` row, a plan with two tables and the row in the second, an en dash,
  no row.
- `tests/unit/team/test_kpis.py`: `windows` (exact, shorter oldest, empty), each key of
  `measure` on row lists built in the test (a change outside the window ignored, the
  bounds included, the `other` box, an empty cost, None cases), `judge`'s four verdicts,
  `show`'s units, `table`'s exact lines, `outliers` (ties, `top`, median 0, empty),
  `outlier_tables`' exact lines, `Markdown`'s two forms, and `change_lines`' every line and fallback.
- `tests/unit/team/test_team_times.py`: `flow.py qa-end` is `qa pack`; `flow.py
  qa-start` and `qa_run.py --check-defects` stay `qa pass`.
  `tests/unit/team/test_time_analysis.py`: `where_time_goes` counts `qa pack` calls in
  the QA group.
- `tests/unit/test_agent_costs.py`: the harvest writes `defects.csv` (rows, empty cells,
  rewritten whole), the read and write failures with their messages and exit 3, the
  `copied` line; `kpis` with every option, the default G1, the usage error, a bad time,
  an unreadable record.
- `tests/unit/test_flow.py`: `report_steps` with and without a G1; `main` passes `--g1`.
- `tests/unit/test_notebooks.py`: the snapshot gains `defects.csv` and `kpis.md`; the
  written copy prints a line starting `| KPI | Target |` and a line starting `Agent runs
  of the window`; the committed notebook has a `## KPIs` heading before `## Costs`.
- `tests/unit/test_qa_files.py`: the two `escaped` problems on sample blocks, and none
  for D-13 or a well-formed D-14 (`none`, and an archived change).
- Tools: ruff (`--no-cache`), mypy strict on `scripts/`, 100% branch coverage of
  `scripts/` (ADR-18). No new dependency.

## Package tree

```
docs/team/
  kpis.md                     (new, the Lead's; D1)
  defects.csv                 (new, harvested; D2)
scripts/
  agent_costs.py              the kpis action and the defects options (D2, D5)
  agent_args.py               (new: iso_date, moved, and iso_time; split for size)
  agent_kpis.py               (new: the kpis action and the defect log read; split for size)
  flow.py                     report --g1 and its step (D5)
  team_lib/
    harvest.py                writes the defects record through a reader it is given (D2)
    kinds.py                  qa pack (D3)
    time_analysis.py          the QA group (D3)
    kpi_records.py            (new, D1)
    kpi_measure.py            (new, D4: Records, measure, judge, show)
    kpi_outliers.py           (new, D4: outliers, outlier_tables)
    markdown.py               (new, D4: Markdown, the notebook's rendered text)
    kpi_lines.py              (new, D5: change_lines)
    kpis.py                   (new, D4: windows, table; the name callers import)
tests/unit/team/
  test_kpi_records.py  test_kpis.py   (new)
tests/fixtures/team-records/
  defects.csv  kpis.md        (new)
```

Corrected during apply: the scripts' 200-line limit split the KPI code by job into the
modules above; `team_lib.kpis` re-exports their names, so the signatures hold, and callers import only
`team_lib.kpis` (`cost` included; the code review's F-08). Two kinds of
module, not one: `kpi_records` reads Markdown tables (as `estimates.py`), `kpis`
computes from rows (as `analysis.py`); each is used by both the notebook and `agent_costs.py
kpis`. Dependency rules unchanged: `team_lib` imports only the standard library and itself;
`agent_costs.py` imports `qa_lib.defects` for the harvest.

## Estimate

Counts: 2 task groups (the devops engineer's library and commands; the Lead's record,
notebook and docs); maker runs: 2 test-engineer, 1-2 devops-engineer; about 32 files (2
new script modules and 4 changed, 2 new test modules and 6 changed, 2 fixtures, 2 new
records and the harvested ones, the notebook and its README, 2 skills, the profile, the
drivers, the risk register, `qa/README.md`, `STRUCTURE.md`, `BACKLOG.md`, `PLAN.md`); no
scenario; about 14 new public names; reviewers: code, prompt audit (two skills, the
profile), architecture if the candidates script triggers, the QA pack (smoke only).
Size: **large** (over 20 files).

Comparable: notebook-analytics (4 groups, 70 files, $36.72, 95 min), speed-up-qa (5, 55,
$26.80, 63 min), build-notifier (3, 40, $23.56, 62 min). Their range is $24-37 and 62-95
min; lowered for fewer groups and maker runs and no decision draft or `/stack` run:
**$18-34, 45-95 min** from G1 to G2. The plan row's medium, $10-23, 45-90 min, was made
before the interview added two KPIs, the G2 command and the escape field.

## Risks

- **RK-31 (new, register):** If the team steers by KPIs computed from approximate records
  (Lead calls attributed by the latest `[name]` prefix, the Lead's share by archive day,
  one time box per role), then a KPI reads met or not met for the wrong reason and a retro
  places a fix on a false signal, against QS-09 and QS-10 for the user who pays for the
  team. Likelihood medium, impact low. Mitigation: reduce: the KPI record states each
  measure's approximation; a retro reads a KPI not met against the acceptance reports
  before placing a fix (D7). Owner: Lead. Review: at every retro. Links: QS-09, QS-10,
  QS-11, B-117, B-124.
- This change: the G2 line reads the work plan's row; a row whose estimate was not
  rewritten at PROPOSE misjudges turnaround and cost; low/low; PROPOSE step 4 already
  writes it, and this change's row is rewritten now.
- This change: the gate's notebook test grows by two cells' work on the snapshot (no new
  kernel); low/low, measured at G2 against ADR-33's 5 s.
