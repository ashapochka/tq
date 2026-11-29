# Work plan

The order in which the team works through the backlog: the project's working plan. The
backlog (`BACKLOG.md`) says what is open and why; this file says what comes next. The
Lead takes the next change from here at INTAKE and updates this file at every CLOSE and
after every grooming (L-32).

Last updated: 2026-11-29, at the CLOSE of reopen-and-purge.

## How the plan is kept

- The plan has four waves, worked in order: tooling, optimization, spec gaps, features.
  The order was the user's, at the grooming of 2026-11-27: clear the outstanding tooling
  and optimization work, then the defects and spec gaps, so the team can concentrate on
  new features.
- Each row is one planned OpenSpec change. Its items are backlog IDs, and each of those
  items' trigger names the change.
- Status is `next`, `planned`, `in progress (<date>)` or `done (<date>, <archive commit>)`.
- Every row not done carries an estimate (L-39): Size (`small`, `medium`, `large`), Cost
  USD and Time min as ranges, the time from G1 to G2, made as
  `.claude/skills/effort-estimation/SKILL.md` describes. A grooming sets it; the design's
  estimate replaces it at PROPOSE; a row that gains an item gets it revised. A done row
  keeps the estimate it had (a dash when none was made); the actuals are in
  `docs/team/estimates.md`. `tests/unit/test_plan.py` checks the columns.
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

Planned changes still to do (rows 15 to 19, 21 and 22): $114-215 and 155-395 minutes from G1
to G2, PROPOSE not included (rows 13 and 14 parked at the CLOSE of
fix-red-ids-and-qa-commands; the earlier ranges from the grooming after retro R-04,
2026-11-28, lowered by R-04's comparison of estimates with actuals, L-28).

## Wave 1: tooling

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 1 | route-external-reads-through-storage | B-64 (with B-59) | done (2026-11-27, 2698bda) | large | 25-50 | 70-160 | Environment, zone database and a new configuration file (version, names, tuning values) are read only through storage classes; Python 3.11 becomes the floor; an ADR extends ADR-04's wording; a fitness test keeps it so |
| 2 | use-sqlite-error-codes | B-65 | done (2026-11-27, 271ad18) | small | 7-13 | 25-60 | Storage failures recognized by SQLite's error codes instead of message text; RK-02 closed |
| 3 | fix-lead-commands | B-46, B-36 | done (2026-11-28, c1faaab) | large | 18-35 | 45-100 | The review-diff path filter; small fixes to the gate, fingerprint and move-guard scripts; the half-done harvest; the estimates test; the plan test; the real-data guard reads quoted text as data; every outstanding defect names its backlog item |
| 4 | improve-review-tooling | B-11, B-60 | done (2026-11-28, 46cdd6a) | large | 14-22 | 20-45 | Spec-review noise, a known-and-accepted list, the calibration bar, saved reports; a decision on a dedicated prompt-audit agent; the L-31 brief wording in the lifecycle |
| 5 | close-qa-runner-gaps | B-20 | done (2026-11-28, 3b40103) | large | 20-40 | 30-75 | The QA runner can hold a write lock (QA verifies D-09), test the data path and `/mnt`, and stop importing test helpers; the missing `commits:` lines of D-01 to D-08 and their check; the area map for the plan and the accepted list |

## Wave 2: optimization

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 6 | retro R-03 | none (the LEARN phase) | done (2026-11-27, c9bb443) | – | – | – | QA's medium trial confirmed, then QA to haiku / high on trial by the user's choice; eight lesson trials applied, L-18 and L-28 extended to R-04 |
| 7 | retro R-04 | none (the LEARN phase) | done (2026-11-28, 20842d1) | – | – | – | QA's haiku / high trial confirmed; the test engineer to sonnet / low on trial by the user's choice; L-18, L-28, L-31 and L-34 applied; the test engineer's time box 15 min |
| 8 | choose-workflow-engine | B-66 | done (2026-11-28, 875a64f) | medium | 8-16 | 20-45 | A `/stack` evaluation of a lightweight CI/CD engine that runs the gates and the lifecycle's scripted steps instead of the Lead, ending in a proposed ADR; adopting it is a later change |
| 9 | add-workflow-script | B-72 | done (2026-11-28, 12a08b8) | medium | 15-25 | 20-50 | ADR-23's level 1: one standard-library guard script runs the lifecycle's scripted steps as named sequences (the red run expecting failure), and the lifecycle, the QA command and the profile name its tasks; the Lead's scripted calls and BUILD's calls per task group measured before and after |
| 10 | review-test-suite | B-67 | done (2026-11-28, 2829b78) | medium | 12-24 | 30-60 | A code-review and architecture pass over the tests and a look at the test engineer's runs, proposing cuts to testing time, test count and cost that keep coverage and every scenario's test; the cuts themselves are a later change |
| 11 | tune-test-engineer-briefs | B-74, B-76 | done (2026-11-29, 59cb5f3) | medium | 10-18 | 20-45 | The Lead's BUILD brief names the test engineer's files, design sections and signatures; its agent file says what to read and run and lists the denied commands with replacements; a test-engineer run holds about 8 test files at most |
| 12 | fix-red-ids-and-qa-commands | B-87, B-88, B-89 | done (2026-11-29, 6f1ba0e) | medium | 10-18 | 25-50 | The `red` task matches parametrized test ids that hold spaces; the QA engineer's agent file gets a table of the commands its hook denies, each with a replacement, checked against its guard; the project hook runs `tq` against a test database instead of asking |
| 15 | tidy-structure-and-tests | B-40, B-48, B-77 | planned | large | 17-30 | 20-50 | One description of the repository's structure; layer tests by allowed edges; one way to add a task in the service; shared test support with the developer's git configuration shut out |

## Wave 3: spec gaps and defects

One defect is open: D-11 (minor), deferred to B-68 in settle-database-failures.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 16 | split-due-expressions | B-01 | next | large | 25-45 | 25-70 | The due-expression grammar becomes its own capability; the wording settled; the time-zone scenario moved; the autumn daylight-saving overlap decided |
| 17 | close-spec-gaps | B-69 | planned | medium | 8-16 | 15-40 | The views' tie order, rules stated twice and error-message checks from the review of 2026-11-28 |
| 18 | settle-database-failures | B-68, B-71, B-85 | planned | medium | 16-34 | 25-65 | A damaged, newer or blocked task database gets its scenario and advice and names its file (D-11); whether a reading command waits for another program's write lock is decided and specified; the data location defined and its `/mnt` refusal completed |
| 19 | polish-cli-wording | B-61, B-63, B-86 | planned | medium | 18-34 | 25-55 | The command-line wording polish left by settle-add-and-due-behavior, and its five minor code points; `tq --help`, an unknown command and a bare `tq when` specified |

## Wave 4: features

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 20 | reopen-and-purge | B-16, B-15, B-49, B-62, B-52 | done (2026-11-29, 5c87601) | large | 35-58 | 55-110 | Undo a mistaken `done`; erase from the bin for good (with a confirmation); task-state rules in the domain. First feature, by the user's choice |
| 21 | decide-notifications | B-70 | planned | medium | 8-16 | 20-45 | ADR-14's start-up spike measured (RK-01, QS-06), and ADR-14 accepted or revised: whether and how the prompt hook is built |
| 22 | add-task-notifications | B-07 | planned | large | 22-40 | 25-70 | Terminal notifications for due tasks: `tq watch` and, if ADR-14 keeps it, the prompt hook; resized after change 21 |

## Parked

| Item | Why parked | Comes back when |
|---|---|---|
| B-45 | Separating the team core from this project's records matters only when the core is copied | the first copy of the team core to another project, or packaging it as a plugin |
| B-73 | ADR-23's level 2 (agents started headlessly) is worth deciding only if level 1 leaves BUILD above four Lead calls per task group; R-05 could not measure it, since no change ran both makers with the tasks in place | retro R-06 |
| B-84 | Allowing two more commands in the maker guard is worth it only if the test engineer is still denied them once B-74 gives it working replacements (the user: not now, at the G2 of review-test-suite) | the first change after tune-test-engineer-briefs whose test-engineer runs still average more than one denied call per run |
| B-75, B-82, B-83 | The change slim-test-layers (large, $18-32, 25-60 min): testing improvements wait while the product comes first (the user, at the G2 of fix-red-ids-and-qa-commands) | the gate's `pytest --cov` run reaches 60 s (53 s on 2026-11-29) |
| B-78, B-79, B-80, B-81 | The change speed-up-test-suite (large, $26-46, 40-90 min, after B-78 gained the user's per-area test sets on 2026-11-29): the same | the gate's `pytest --cov` run reaches 60 s |
| B-90 | Whether the code reviewer's over-reading comes from its brief, the diff or its reading rules needs the run figures of a retro (the user's note at the G2 of fix-red-ids-and-qa-commands) | retro R-06, or a code review above 1 USD per run |

## Not yet placed

- B-91 (delete the real-data guard that no hook runs; medium, $6-12, 20-40 min): accepted at the G2 of fix-red-ids-and-qa-commands, for the first light-lane slot after the next product change
- B-92 (the QA runner's pseudo-terminal, many-task database and long-ID tokens; medium, $6-12, 20-40 min): from QA run R-23 of reopen-and-purge, for the first light-lane slot after it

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
- 2026-11-28, grooming (nothing dropped or merged), approved by the user with its three
  recommendations:
  - The user made it a rule that every open backlog item and every planned change carries
    an estimate of size, cost and time (L-39); the plan gained the Size, Cost USD and Time
    min columns, and the done rows show the estimates made at their PROPOSE.
  - close-spec-gaps split in two: B-61 and B-63 move to the new polish-cli-wording, since
    the five items together came to about $36-63, above the costliest change so far
    ($33.92), and the wording and code work differs from adding scenarios.
  - B-07 split: its ADR-14 decision and start-up spike became B-70, decide-notifications,
    ahead of add-task-notifications, since the spike decides whether the prompt hook is
    built at all.
  - B-67 placed as review-test-suite in wave 2, after choose-workflow-engine and before
    tidy-structure-and-tests, which rewrites the layer tests and should follow the
    review's proposals.
- 2026-11-28, CLOSE of close-qa-runner-gaps: the user chose all of B-20 and the move of the
  `/mnt` refusal to failure-reporting at PROPOSE, and during VERIFY made it a rule that
  every agent run is time-boxed and an overrun's cause is chased (L-40). QA verified D-09.
  New items: D-11 and two QA observations joined B-68 (close-spec-gaps, re-estimated
  $24-42, 45-100 min); a UX finding and a QA observation joined B-61 (polish-cli-wording,
  re-estimated $15-28, 25-60 min); B-71 (does a reader wait for a write lock) waits under
  "Not yet placed". choose-workflow-engine is now `next`.
- 2026-11-28, grooming after retro R-04 (nothing dropped or merged), approved by the user:
  - close-spec-gaps split in two: B-68 moved to the new settle-database-failures with B-71,
    which waited under "Not yet placed", since close-spec-gaps at $24-42 was above the
    costliest change so far ($33.92) and both items change how storage opens the file.
  - The time ranges of rows 10, 11, 14, 15 and 17 came down: at R-04 no recorded time fell
    inside its range, and the recorded times are 14 to 67 min without the stalled run (L-28).
  - B-67's "or retro R-04" condition fired; by the recommendation the user approved,
    choose-workflow-engine stays first, since the Lead is 68% of the team's cost and B-66
    aims at that, and B-67's trigger now names only its change.
  - The user kept the test engineer off haiku but moved it to sonnet / low on trial (roster).
- 2026-11-28, CLOSE of choose-workflow-engine: the user chose to compare both levels and to
  stay local at PROPOSE, and accepted ADR-23 (no engine: one standard-library script) and
  the recommended placement at G2: B-72 becomes add-workflow-script, right after this change
  and before review-test-suite, since it cuts the Lead's share (68% at R-04) directly; B-73
  (level 2) is parked until the first retro after it.
- 2026-11-28, CLOSE of add-workflow-script: the user ran it in the same session as
  choose-workflow-engine ("closely related"), chose at PROPOSE that the software engineer
  builds the script and the Lead then protects it, and that the lifecycle requires the tasks.
  During BUILD the user had the makers allowed to search (L-41); at G2 the user accepted and
  had every hooked agent search (the QA engineer too) and the real-data guard stop asking about
  prose (L-43, "fix it now" for its second-round gap). No backlog item was added; review-test-suite
  is now `next`.
- 2026-11-28, CLOSE of review-test-suite: at PROPOSE the user chose all tests, measuring first,
  a report with backlog items, transcript digests read by opus, and agent cost first. At G2
  the user accepted every recommendation:
  - the ten proposals became B-74 to B-83, placed as three new changes ahead of
    tidy-structure-and-tests, in the report's ranking (cost first);
  - tidy-structure-and-tests gained B-77 (shared test support), re-estimated $22-38, 25-60 min;
  - the two major test gaps were closed before CLOSE;
  - RK-08 joined the register;
  - B-84 (the guard allowance, "not now") is parked.

  tune-test-engineer-briefs is now `next`.
- 2026-11-28, after the second whole-spec review of that day: the user approved deferring its
  six minor findings:
  - B-85 (F-03 to F-06, the data location and its `/mnt` refusal) joins
    settle-database-failures, which changes how storage opens that location; re-estimated
    $16-34, 25-65 min;
  - B-86 (F-01, F-02: `tq --help`, an unknown command, a bare `tq when`) joins
    polish-cli-wording, the command-line change, rather than close-spec-gaps, which would
    then pass the costliest change so far; re-estimated $18-34, 25-55 min.
- 2026-11-29, CLOSE of tune-test-engineer-briefs: at PROPOSE the user chose a test that checks
  the denied-command tables against the guard and the same brief rules for the software
  engineer. Two new items fit no row and wait under "Not yet placed": B-87 (the red task
  and spaced test ids) and B-88 (QA's table of denied commands). slim-test-layers is now
  `next`; retro R-05 is due first.
- 2026-11-29, grooming after retro R-05 (nothing dropped or merged), approved by the user with
  its two recommendations:
  - B-87 and B-88 became fix-red-ids-and-qa-commands, placed before slim-test-layers, since
    `tests/unit/test_guard_makers.py` alone holds 363 test ids with spaces and slim-test-layers'
    red runs name guard cases that the `red` task cannot match yet;
  - B-73 is parked again until retro R-06, the first that can measure the Lead's calls per
    task group with both makers (L-42);
  - the QA engineer stays on haiku / high (no move to haiku / medium).
- 2026-11-29, PROPOSE of fix-red-ids-and-qa-commands: the user asked for a separate test
  database instead of the real-data guard's questions ("Can you just create a separate
  database solely for testing purposes!?"); that is B-89, added to row 12, whose estimate
  rose from small, $5-10, 15-30 min to medium, $10-18, 25-50 min.
- 2026-11-29, CLOSE of fix-red-ids-and-qa-commands: the user turned the real-data hook off
  (L-47) and set the course (L-46): the product comes first. reopen-and-purge (row 20) is
  `next` by the user's choice; the testing improvements (rows 13 and 14, slim-test-layers and
  speed-up-test-suite) are parked until the gate's coverage run reaches 60 s; tooling is
  frozen until the spec-gap and defect changes and a first feature are done, except work that
  blocks the product or endangers the real data; the user also chose a light lane for small
  tooling fixes, rituals every 8 archives, and dropping tooling items with no blocking
  trigger, which the next grooming applies. New: B-90 (parked to R-06) and B-91 (not yet
  placed).
- 2026-11-29, PROPOSE of reopen-and-purge: the user named the command `undo` (not
  `reopen`) and chose purge by IDs or `--all` with a `[y/N]` question and `--yes`. B-62 moved
  from tidy-structure-and-tests (re-estimated $17-30, 20-50 min) into this change, since the
  new service methods would pass the 200-line limit of `service/tasks.py` and B-62's own
  trigger fires; this change re-estimated $25-40, 40-80 min.
- 2026-11-29, G1 of reopen-and-purge: the user chose a plain delete for purge (option a of
  the architect's F-01; RK-11 accepted), kept B-62 here, and included B-52, whose trigger
  fired because this change edits the task-completion and task-removal specs. B-52 left
  close-spec-gaps (now B-69 alone: medium, $8-16, 15-40 min); this change re-estimated
  large, $35-58, 55-110 min, above the costliest change so far ($33.92) by the user's choice.
- 2026-11-29, CLOSE of reopen-and-purge: the user accepted ADR-24 (purge, superseding
  ADR-07), ADR-25 (a command's own texts may live in its `cli` module) with RK-12, and moved
  the prompts-on-stderr question to B-61. New items: B-92 (QA runner directives, not yet
  placed); B-61 and B-78 extended (B-78 with the user's per-area test sets). The user asked
  for a grooming right after this CLOSE (L-48). split-due-expressions is `next` by the
  strategy of L-46 (spec gaps and defects before more tooling).

## Done

| Change | Closed | Commit | Items |
|---|---|---|---|
| settle-add-and-due-behavior | 2026-11-27 | 369e591 | B-21, B-19, B-31, B-03 |
| route-external-reads-through-storage | 2026-11-27 | 2698bda | B-64 |
| use-sqlite-error-codes | 2026-11-27 | 271ad18 | B-65 |
| fix-lead-commands | 2026-11-28 | c1faaab | B-46, B-36 |
| improve-review-tooling | 2026-11-28 | 46cdd6a | B-11, B-60 |
| close-qa-runner-gaps | 2026-11-28 | 3b40103 | B-20 |
| choose-workflow-engine | 2026-11-28 | 875a64f | B-66 |
| add-workflow-script | 2026-11-28 | 12a08b8 | B-72 |
| review-test-suite | 2026-11-28 | 2829b78 | B-67 |
| tune-test-engineer-briefs | 2026-11-29 | 59cb5f3 | B-74, B-76 |
| fix-red-ids-and-qa-commands | 2026-11-29 | 6f1ba0e | B-87, B-88, B-89 |
| reopen-and-purge | 2026-11-29 | 5c87601 | B-16, B-15, B-49, B-62, B-52 |
