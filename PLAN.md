# Work plan

The order in which the team works through the backlog: the project's working plan. The
backlog (`BACKLOG.md`) says what is open and why; this file says what comes next. The
Lead takes the next change from here at INTAKE and updates this file at every CLOSE and
after every grooming (L-32).

Last updated: 2026-11-28, at the CLOSE of improve-review-tooling.

## How the plan is kept

- The plan has four waves, worked in order: tooling, optimization, spec gaps, features.
  The order was the user's, at the grooming of 2026-11-27: clear the outstanding tooling
  and optimization work, then the defects and spec gaps, so the team can concentrate on
  new features.
- Each row is one planned OpenSpec change. Its items are backlog IDs, and each of those
  items' trigger names the change.
- Status is `next`, `planned`, `in progress (<date>)` or `done (<date>, <archive commit>)`.
- At CLOSE, the Lead marks the change done, sets the next row to `next`, and adds any new
  backlog item to the row it belongs to. A new item that fits no row goes under
  "Not yet placed" until a grooming places it.
- Keeping this plan and grooming the backlog are rituals of the team's lifecycle
  (`.claude/skills/change-lifecycle/SKILL.md`, Rituals and section 7, L-33): a grooming
  rewrites this plan after the user approves its brief.
- A user's request can reorder the rows. The Lead records the reason under "Changes to
  this plan".
- Every open backlog item appears exactly once, in a row, under "Parked" or under
  "Not yet placed".

## Wave 1: tooling

| # | Change | Items | Status | What it gives |
|---|---|---|---|---|
| 1 | route-external-reads-through-storage | B-64 (with B-59) | done (2026-11-27, 2698bda) | Environment, zone database and a new configuration file (version, names, tuning values) are read only through storage classes; Python 3.11 becomes the floor; an ADR extends ADR-04's wording; a fitness test keeps it so |
| 2 | use-sqlite-error-codes | B-65 | done (2026-11-27, 271ad18) | Storage failures recognized by SQLite's error codes instead of message text; RK-02 closed |
| 3 | fix-lead-commands | B-46, B-36 | done (2026-11-28, c1faaab) | The review-diff path filter; small fixes to the gate, fingerprint and move-guard scripts; the half-done harvest; the estimates test; the plan test; the real-data guard reads quoted text as data; every outstanding defect names its backlog item |
| 4 | improve-review-tooling | B-11, B-60 | done (2026-11-28, 46cdd6a) | Spec-review noise, a known-and-accepted list, the calibration bar, saved reports; a decision on a dedicated prompt-audit agent; the L-31 brief wording in the lifecycle |
| 5 | close-qa-runner-gaps | B-20 | next | The QA runner can hold a write lock (QA verifies D-09), test the data path and `/mnt`, and stop importing test helpers; the missing `commits:` lines of D-01 to D-08 and their check; the area map for the plan and the accepted list |

## Wave 2: optimization

| # | Change | Items | Status | What it gives |
|---|---|---|---|---|
| 6 | retro R-03 | none (the LEARN phase) | done (2026-11-27, c9bb443) | QA's medium trial confirmed, then QA to haiku / high on trial by the user's choice; eight lesson trials applied, L-18 and L-28 extended to R-04 |
| 7 | choose-workflow-engine | B-66 | planned | A `/stack` evaluation of a lightweight CI/CD engine that runs the gates and the lifecycle's scripted steps instead of the Lead, ending in a proposed ADR; adopting it is a later change |
| 8 | tidy-structure-and-tests | B-40, B-48, B-62 | planned | One description of the repository's structure; layer tests by allowed edges; one way to add a task in the service |

## Wave 3: spec gaps and defects

No defect is open: D-09 is fixed and waits only for QA's verification, in change 5.

| # | Change | Items | Status | What it gives |
|---|---|---|---|---|
| 9 | split-due-expressions | B-01 | planned | The due-expression grammar becomes its own capability; the wording settled; the time-zone scenario moved; the autumn daylight-saving overlap decided |
| 10 | close-spec-gaps | B-52, B-61, B-63, B-68, B-69 | planned | The rm/restore boundaries, multi-ID cases, ID non-reuse and priority Purpose; the command-line wording polish; five minor code points; the views' tie order, rules stated twice and error-message checks from the review of 2026-11-28 |

## Wave 4: features

| # | Change | Items | Status | What it gives |
|---|---|---|---|---|
| 11 | reopen-and-purge | B-16, B-15, B-49 | planned | Undo a mistaken `done`; erase from the bin for good (with a confirmation); task-state rules in the domain. First feature, by the user's choice |
| 12 | add-task-notifications | B-07 | planned | Terminal notifications for due tasks: a decision on ADR-14 and a start-up spike (RK-01), then `tq watch` and the prompt hook |

## Parked

| Item | Why parked | Comes back when |
|---|---|---|
| B-45 | Separating the team core from this project's records matters only when the core is copied | the first copy of the team core to another project, or packaging it as a plugin |

## Not yet placed

- B-67 (review the tests and the test engineer's work for time, count and cost), added
  by the user during use-sqlite-error-codes.

## Changes to this plan

- 2026-11-27: plan written from the grooming at the close of settle-add-and-due-behavior.
  - The user put B-64 first and folded B-59 into it.
  - B-61 and B-63 move to close-spec-gaps, so that B-64 stays focused.
  - reopen-and-purge comes before notifications.
- 2026-11-27, PROPOSE of route-external-reads-through-storage: the user raised the Python
  floor to 3.11 for the configuration file and added the switch to SQLite error codes,
  then split it into its own change, use-sqlite-error-codes (B-65), right after.
- 2026-11-27, CLOSE of route-external-reads-through-storage: the retro R-03 is due (4
  archives not in `docs/team/.retro`), and the lifecycle's Rituals run it, then a grooming,
  before the next INTAKE (L-33); it goes ahead of use-sqlite-error-codes.
- 2026-11-27, grooming after retro R-03 (nothing dropped or merged): the user placed B-66
  as choose-workflow-engine at the start of wave 2, since it serves the Lead's cost (58% of
  the team's at R-03) and the wave 1 script fixes are needed whatever engine is chosen;
  B-60, whose R-03 condition fired, stays in improve-review-tooling; the QA engineer moves
  to haiku / high as an experiment, by the user's choice (roster).
- 2026-11-27, CLOSE of use-sqlite-error-codes: B-68 (a damaged database's scenario and
  advice, from its reviews) joins close-spec-gaps; B-67 (the user's request to review the
  tests and the test engineer's work) waits under "Not yet placed" for the next grooming
  or retro R-04; QA R-14's runner notes went into B-20.
- 2026-11-28, CLOSE of fix-lead-commands: the user dropped B-14's backlog listing script at
  PROPOSE (the plan and its new test do the grouping); after the G2 report the user had the
  guard regressions F-10 and F-11 fixed before accepting. No backlog item was added; B-67
  still waits under "Not yet placed".
- 2026-11-28, CLOSE of improve-review-tooling: the user chose all four recommendations at
  PROPOSE (drop the heuristic, one accepted list, a prompt-auditor agent, calibrate now);
  at G2 the user had the second-round findings and a seventh planted defect done before
  accepting, and made it a rule that minor findings are fixed before acceptance (L-38).
  QA R-16's two records gaps went into B-20, close-qa-runner-gaps, now `next`. No backlog
  item was added; B-67 still waits under "Not yet placed".
- 2026-11-28, after the whole-spec review of that day: the user accepted all 14 findings
  into the backlog. F-01, F-07, F-09, F-12 and F-13 joined B-01 (split-due-expressions),
  and F-03 to F-06 and F-14 joined B-52. F-02, F-08, F-10 and F-11 became B-69, placed in
  close-spec-gaps beside B-52. The user will groom the backlog in a clean session.

## Done

| Change | Closed | Commit | Items |
|---|---|---|---|
| settle-add-and-due-behavior | 2026-11-27 | 369e591 | B-21, B-19, B-31, B-03 |
| route-external-reads-through-storage | 2026-11-27 | 2698bda | B-64 |
| use-sqlite-error-codes | 2026-11-27 | 271ad18 | B-65 |
| fix-lead-commands | 2026-11-28 | c1faaab | B-46, B-36 |
| improve-review-tooling | 2026-11-28 | 46cdd6a | B-11, B-60 |
