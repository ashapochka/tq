# Proposal

## Why

The user asked for KPIs of the project's development, "some of them grounded on QAS"
(B-117, at speed-up-qa's G1), and, at notebook-analytics' G2, for the outliers the charts
show to be "gradually optimized" (B-124). Today the team's turnaround, cost and QA time
are measured only as free text in each acceptance report and as charts without targets;
no record says what counts as a good window, and the defect log cannot tell which change
let a defect through. Retro R-08, the next one, reads these from the analytics notebook,
so this change lands before it.

## What Changes

- **A KPI record**, `docs/team/kpis.md`: seven KPIs, each with its measure, unit, target
  and the quality scenario or rule it is grounded on (the user's choice at the interview):
  turnaround (QS-09, at least 80% of a window's changes within their minutes), cost per
  change (QS-10, at least 90% within their cost), escaped defects (no crash or wrong
  escape), QA pack time (QS-11, a median `qa-end` pass of at most 150 s), QA engineer time
  (QS-11, every run within 20 minutes), the Lead's share of cost (a trend, no target yet:
  B-125), and time-box overruns (L-40, at most 10% of a window's agent runs). The record
  also holds each role's time box, which `change-lifecycle` now points to. A target
  changes here, not in code.
- **An escape field in the defect log**: from D-14 on, every defect gets `escaped:
  <archived change>` or `escaped: none` when the Lead triages it. The harvest copies the
  defect log into a new record, `docs/team/defects.csv`, for the notebook.
- **A QA pack kind in the time records**: the Lead's `flow.py qa-end` calls get their own
  kind, `qa pack`, so the pack's time is not mixed with short runner calls such as
  `--check-defects`.
- **KPIs in the notebook**: a new first section of `notebooks/team-analytics.ipynb`
  prints the KPI table: one column per window of 8 changes, oldest first, each cell the
  value and met or not met. A second part lists the outliers (B-124): the agent runs of
  the window, the tests and the QA scenarios that take 3 times their median or more, the
  5 largest of each.
- **KPIs at every G2** (the user's choice): a new `agent_costs.py kpis` command prints one
  change's KPI lines: its minutes and cost against its estimate (the work plan's row), its
  QA pack and QA engineer times, the Lead's share and the overruns. The workflow
  script's `report` task runs it, with the G1 time the Lead gives as `--g1`.
- **The retro** copies the KPI table into its retro-log entry and reviews the outliers:
  it names the largest, finds their cause in the records, and places one or two fixes as
  backlog items (B-124).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The KPIs are team tooling; `tq` and its specs do not change.

## Impact

- Backlog: B-117, B-124
- Related, not completed: B-125 (a target for the Lead's share, the user's postponement at
  this interview); B-123 and B-98 (split-test-sets, which may read the outlier list).
- Decision: none drafted. The targets are records, kept in `docs/team/kpis.md`; ADR-33's
  rule 2 holds, since the notebook reads the defects through a harvested record in
  `docs/team/`.
- Tests (test engineer): `tests/unit/team/test_team_times.py`,
  `tests/unit/team/test_time_analysis.py`, new `tests/unit/team/test_kpis.py`, new
  `tests/unit/team/test_kpi_records.py`, `tests/unit/test_agent_costs.py`,
  `tests/unit/test_flow.py`, `tests/unit/test_notebooks.py`, `tests/unit/test_qa_files.py`;
  new fixtures `tests/fixtures/team-records/defects.csv` and
  `tests/fixtures/team-records/kpis.md`.
- Code (devops engineer): `scripts/team_lib/kinds.py`, `scripts/team_lib/time_analysis.py`,
  new `scripts/team_lib/kpi_records.py` and `scripts/team_lib/kpis.py` (corrected during
  apply: with `kpi_measure.py`, `kpi_outliers.py`, `kpi_lines.py`, `scripts/agent_args.py`
  and `scripts/agent_kpis.py`, split for size; and `scripts/team_lib/harvest.py`),
  `scripts/agent_costs.py`, `scripts/flow.py`.
- Lead: new `docs/team/kpis.md`; `docs/team/defects.csv` and the other records (the first
  harvest); `notebooks/team-analytics.ipynb` and `notebooks/README.md`; `qa/README.md`;
  `.claude/skills/change-lifecycle/SKILL.md`, `.claude/skills/team-retro/SKILL.md`;
  `docs/team/profile.md`; `docs/architecture/drivers.md` (QS-09 to QS-11 name the KPI
  record); `docs/architecture/risks.md` (RK-30); `STRUCTURE.md`; `BACKLOG.md`; `PLAN.md`.
- Not changed: the product, its specs, the gate command, the agents' files, `CLAUDE.md`.

## Assumptions

- A window is a run of 8 consecutive rows of the estimates record, counted back from the
  newest, as the notebook's existing `WINDOW`; the oldest window may be shorter. The
  retro's own window (the changes since the last retro) is usually the newest column.
- The Lead's share of a window is measured over the UTC days from the window's first
  archive date to its last: the ledger dates Lead sessions by day, not by change. A
  change's share at G2 is its Lead session's cost against that cost plus the change's
  agents.
- A role's time box is the one the record lists, or `other`'s; a role that does both
  short and long kinds of run (the spec reviewer, the architect) gets the longer box.
- Escapes are attributed from D-14 on only; D-01 to D-13 are not back-filled.
- The G1 time is the one the Lead notes at "apply" (`effort-estimation`, Clock); without
  `--g1`, the command takes the start of the change's first test-engineer run, as the
  estimates record does for a fast-lane fix.
- A `qa-end` pass's command time stands for the pack's time: the defect check and the
  diff it adds take about a second.
- Re-harvesting re-kinds the Lead calls whose transcripts still exist (the harvest
  replaces rows by key); a call whose transcript is gone keeps `qa pass`.
