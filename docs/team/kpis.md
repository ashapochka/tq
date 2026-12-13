# KPIs

The agent team's key performance indicators (B-117, add-team-kpis): what a good stretch of
work looks like, measured from the team's committed records
(map: run records, estimates record). Each KPI is measured over a window of 10 changes of
the estimates record (`estimates.md`), counted back from the newest, and shown:

- per window, in the first section of the analytics notebook (map: notebooks), whose
  table each retro copies into its retro-log entry;
- for one change, in its acceptance report: the agent costs script's `kpis` action
  (profile: Scripts), run by the workflow script's `report` task.

The team tools' KPI reader, `team_lib.kpi_records`, reads the two tables below: a target or
a time box is changed here, not in code. A target of `-` shows the KPI as a trend.

## KPIs

| Key | KPI | Measure | Unit | Target | Grounded on | Owner |
|---|---|---|---|---|---|---|
| turnaround | Turnaround | changes whose minutes from G1 to G2 are at or under their estimate's upper bound | % | >= 80 | QS-09 | Lead |
| cost | Cost per change | changes whose cost is at or under their estimate's upper bound | % | >= 90 | QS-10 | Lead |
| escapes | Escaped defects | crash or wrong defects whose `escaped` names a change of the window | defects | <= 0 | the tier rules (`team-retro`): blocker and major escapes | code-reviewer, qa-engineer |
| qa-pack | QA pack time | the median seconds of the Lead's `qa-end` passes | s | <= 150 | QS-11 | qa-engineer |
| qa-engineer | QA engineer time | the longest QA engineer run | min | <= 20 | QS-11 | qa-engineer |
| lead-share-team | Lead's share of cost in team changes | the window's team changes: their actual cost less their agents' cost, of their actual cost | % | <= 70 | the user's targets at the grooming after retro R-10, 2026-12-08 (B-162; before it, one target of 50%: B-125, L-61) | Lead |
| lead-share-other | Lead's share of cost in other changes | the same, for the window's other changes | % | <= 40 | the user's targets at the grooming after retro R-10, 2026-12-08 (B-162) | Lead |
| overruns | Time-box overruns | agent runs longer than their role's time box | % | <= 10 | L-40 | every agent |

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

## Agent KPIs

Each role's KPIs over the same window, for the roles each KPI's Roles cell names (`every
role` for all; a role it does not name shows `-`), shown per role by the agent costs script's `roles`
action (profile: Scripts) and in the analytics notebook's KPI section; the performance
review weighs them (`team-retro`, step 6). Their targets start as trends (`-`); the first
review cycle's baseline gives the targets the grooming after it proposes (the user's
choice at the PROPOSE of add-performance-review, 2026-12-09).

| Key | KPI | Measure | Unit | Target | Roles |
|---|---|---|---|---|---|
| findings-kept | Findings kept | the share of a checker's findings not dismissed | % | - | code-reviewer, prompt-auditor, ux-reviewer, spec-reviewer, solution-architect, stack-evaluator, subject-matter-expert, qa-engineer, performance-reviewer, security-architect |
| runs-per-group | Runs per task group | a maker's runs over the task groups it served | runs | - | test-engineer, software-engineer, devops-engineer |
| role-overruns | Role overruns | a role's runs longer than its time box | % | - | every role |
| cost-per-run | Cost per run | the median cost of a role's runs | $ | - | every role |

## How each is measured

The records are approximate in the ways below (RK-31): read a KPI that is not met against
the acceptance reports before placing a fix.

- **Turnaround** and **Cost per change**: the estimates record's Actual and Estimate
  columns. A change without an estimate (before add-architecture-method-skills, or a
  fast-lane fix) is left out. At G2 the change's estimate is its work plan row, and its
  cost is its agents plus its own part of the Lead session (`kpis`' `Lead:` line).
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
- **Lead's share of cost** (two KPIs, one per kind of change): a change's kind is `team`
  when most of its work lies in the Lead's own lane (skills, agents, commands, team docs
  and records, the guard scripts, settings, the specs), and `other` when most of it lies
  in a maker's lane (the source, the tests, the other scripts, the team's own tools under
  `scripts/team/` included, the build files); a change with both takes the kind of most
  of its work, and a tie is `other` (the user's choice, 2026-12-09). The kind follows the
  files' lane, not whom the change serves: a change to the team's tools under
  `scripts/team/` is `other`, one to the guard scripts `team`.
  The Lead sets the kind with the estimate in the work plan's row (for a change without a
  row, such as a fast-lane fix, at CLOSE), and CLOSE copies it into the estimates
  record's Kind column. A change's Lead part is its actual cost less its agents' cost in
  the cost ledger. Since charge-own-session-share (B-177), G2 charges a change only its own
  part of its session, split as `measures --session` splits that session: the calls from
  the first one that names the change (a `[name]` prefix or a notice title) to the next one
  that names another. The Lead's calls before the change is first named count to no change,
  so actuals from B-177 on read lower than earlier ones, even for one-change sessions. The
  Lead's work between two changes counts to the earlier one, which raises that change's
  share. Agent runs tagged with the change after G2 (the CLOSE drafter) count toward its
  agents though its actual cost was fixed at G2, so the share reads slightly low. A window takes only its changes of the KPI's kind that have an actual
  cost; a window without one shows `-`. At G2 the report shows only the line of the
  change's kind (from its plan row), and says so when the change has no plan row or its
  row has no kind.
- **Time-box overruns**: one box per role, so a role with both short and long kinds of run
  (the spec reviewer, the architect) takes the longer, `other`'s.
- **Findings kept**: from the `## Reviews` table of each window change's acceptance report
  (map: archived changes), per checker (the role name that opens the row's Agent cell, as
  in `prompt-auditor round 1`): the Findings column's leading number is its
  findings, the Dismissed column's leading number those dismissed (`-` counts as none);
  a row's dismissed count is taken at most up to its findings (a QA row may dismiss
  observations it does not count as findings); kept is the findings not dismissed, of all
  its findings, and has no value for a checker that raised none.
- **Runs per task group**: from the work records' `tasks` column (map: work records); a task
  `1.2` serves group 1. A maker's runs in the window over the distinct (change, group) pairs
  they served; a run is linked to its work row by its run id, and one with no task, or no
  work row, counts in neither number.
- **Role overruns**: the share of a role's runs in the window longer than its time box
  (the run times; the `other` box for a role the time-box table does not list).
- **Cost per run**: the median of a role's cost-ledger rows in the window, one per run and
  model, so a run that used two models counts twice.
