# KPIs

The agent team's key performance indicators (B-117, add-team-kpis): what a good stretch of
work looks like, measured from the team's committed records
(map: run records, estimates record). Each KPI is measured over a window of 8 changes of
the estimates record (`estimates.md`), counted back from the newest, and shown:

- per window, in the first section of the analytics notebook (map: notebooks), whose
  table each retro copies into its retro-log entry;
- for one change, in its acceptance report: the agent costs script's `kpis` action
  (profile: Scripts), run by the workflow script's `report` task.

The team tools' KPI reader, `team_lib.kpi_records`, reads the two tables below: a target or
a time box is changed here, not in code. A target of `-` shows the KPI as a trend.

## KPIs

| Key | KPI | Measure | Unit | Target | Grounded on |
|---|---|---|---|---|---|
| turnaround | Turnaround | changes whose minutes from G1 to G2 are at or under their estimate's upper bound | % | >= 80 | QS-09 |
| cost | Cost per change | changes whose cost is at or under their estimate's upper bound | % | >= 90 | QS-10 |
| escapes | Escaped defects | crash or wrong defects whose `escaped` names a change of the window | defects | <= 0 | the tier rules (`team-retro`): blocker and major escapes |
| qa-pack | QA pack time | the median seconds of the Lead's `qa-end` passes | s | <= 150 | QS-11 |
| qa-engineer | QA engineer time | the longest QA engineer run | min | <= 20 | QS-11 |
| lead-share | Lead's share of cost | the Lead sessions' cost on the window's days, of all cost on those days | % | <= 50 | the user's target at the grooming after retro R-08, 2026-12-03 (B-125, L-61) |
| overruns | Time-box overruns | agent runs longer than their role's time box | % | <= 10 | L-40 |

## Time boxes

Each role's time box, about twice its usual run (`change-lifecycle`, Starting agents; set
at retros R-04 to R-06, L-40). A role not listed takes `other`'s.

| Role | Minutes |
|---|---|
| test-engineer | 10 |
| software-engineer | 10 |
| devops-engineer | 10 |
| code-reviewer | 10 |
| ux-reviewer | 10 |
| prompt-auditor | 10 |
| other | 20 |

## How each is measured

The records are approximate in the ways below (RK-31): read a KPI that is not met against
the acceptance reports before placing a fix.

- **Turnaround** and **Cost per change**: the estimates record's Actual and Estimate
  columns. A change without an estimate (before add-architecture-method-skills, or a
  fast-lane fix) is left out. At G2 the change's estimate is its work plan row, and its
  cost is its agents plus the whole Lead session.
- **Escaped defects**: the defect log's `escaped` field (from D-14 on; set by the Lead at
  triage), copied into the defects record (map: defects record) by the harvest. A window's
  count grows when a later QA run or the user finds a defect one of its changes let through.
  Until a defect carries the field, every window shows `-`; after that, windows archived
  before D-14 read 0 without having been watched.
- **QA pack time**: the seconds of the Lead's `qa-end` workflow task (profile: Scripts),
  which runs the pack (and, when a change selects it, the slow set) plus the defect check.
  QS-11 allows 290 s for a pack with the slow set: a change that selects it may read not met
  at G2 while within QS-11; the window's median rarely does. Calls are given to a change by
  the latest `[name]` prefix of an agent run in the session.
- **QA engineer time**: the agent run times (map: time records), first to last transcript
  line of each run.
- **Lead's share of cost**: the cost ledger dates a Lead session by its last response,
  not by change, so a window's share covers the UTC days from its first archive date to
  its last; work on other things those days counts too. The oldest windows predate some
  of the ledger's Lead rows and may read low.
- **Time-box overruns**: one box per role, so a role with both short and long kinds of run
  (the spec reviewer, the architect) takes the longer, `other`'s.
