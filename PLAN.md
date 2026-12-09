# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-09, at the close of qa-exact-clock.

## At a glance

- **In progress:** none.
- **Next:** add-performance-review (wave 14).
- **To do:** 4 changes, $36-76 and 80-160 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 9 items (B-115, B-116, B-120, B-129, B-142, B-157, B-158, B-163, B-166), each until its own condition (see Parked). **Not yet placed:** 5 items (B-171, B-172, B-173, B-174, B-175); a grooming is due now.
- **Watch:** the Lead's share was 68% at R-10 (64% at R-09; target at most 50% until B-162 split it: at most 70% for team changes and at most 40% for other changes, the user's targets at the grooming after R-10; at split-lead-share-kpi the newest window read 80% and 60%). The
  gate's `pytest --cov` run has a median of about 39 s since notebook-analytics (+7.0 s
  for the notebook kernel tests, accepted; B-123, B-98 and split-test-sets answer it).
  The full gate's pytest took 31.8 s in check-skill-standard's last gate (rechecked at R-10),
  and the kernel tests sum to 27.1 s (+2.4 s since R-09). A narrowed run (`run_gates.py --changed`, ADR-36) takes about 25 s for product only,
  30 s for tooling only and 5 s for records only. The
  QA pack (`qa-end`, `fixes`) takes 126-130 s, inside QS-11's 150 s (ADR-32).

## How the plan is kept

- The waves are worked in order, and so are the rows inside a wave. A row is one OpenSpec
  change, and its items are backlog IDs whose triggers name that change.
- Status: `next`, `planned`, `in progress (<date>)` or `done (<date>, <archive commit>)`.
- Every row not done carries an estimate (L-39) of size, cost and time. It also carries its kind, `team` or `other`, as the KPI record defines it (`docs/team/kpis.md`, How each is measured); the Lead sets it with the estimate. Cost and time are
  ranges for G1 to G2, made as `.claude/skills/effort-estimation/SKILL.md` says. Actuals
  are in `docs/team/estimates.md`.
- At CLOSE, the change is marked done, the next row set `next`, and each new backlog item
  placed in its row or under "Not yet placed" (`change-lifecycle`, CLOSE step 5). A grooming rewrites the plan after the
  user approves its brief (`change-lifecycle`, section 7).
- When the last row of a wave is done, its rows move to the Done table at the end and the wave's section is deleted; "Changes to this plan" keeps only the latest day's entries (the older ones stay in git history).
- Every open backlog item appears exactly once: in a row, under "Parked" or under "Not yet
  placed". A low-priority item is parked, never dropped (L-49). `tests/records/unit/test_plan.py`
  checks this and the columns.
- The plan stays readable at a glance (L-48): the summary above, and only the latest
  changes to the plan below.

## Wave 14: the QA clock and the performance review

The order was approved at the grooming of 2026-12-08: product before harness; the interviews early because every question gets easier to read; the older rows' estimates revised by calibrate-estimates' correction (x0.66, x0.50).

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 62 | qa-exact-clock | B-134 | done (2026-12-09, 958d3a1) | medium | other | 6-9 | 10-20 | The QA runner sets the clock to an exact instant, so QA can pin the product's time-of-day rules |
| 63 | add-performance-review | B-156 | next | large | team | 20-40 | 55-110 | A performance reviewer agent reviews every agent, the Lead and every skill about every 10 changes, with each agent's self-evaluation and an evaluation of its trajectories (how it reasons to its results, to find glitches and inefficiencies), tied to the KPIs |

## Wave 15: spec moves, the debugging method and the test review

The order was approved at the grooming of 2026-12-08: product before harness; the interviews early because every question gets easier to read; the older rows' estimates revised by calibrate-estimates' correction (x0.66, x0.50).

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 64 | regroup-spec-requirements | B-170, B-132 | planned | small | other | 4-9 | 10-20 | Each moved requirement gets one home |
| 65 | add-root-cause-method | B-167 | planned | small | team | 5-10 | 5-10 | `tdd-red-green` gets a short method for finding a defect's cause; `exploratory-testing` shrinks repros by halves |
| 66 | review-test-parametrization | B-165 | planned | medium | other | 7-17 | 10-20 | A review of the tests for data-driven parametrization, with a proposal |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-115 | Answer the team from the phone: replies to a notice reach the Lead | the user asks |
| B-116 | Switch the phone notices to Pushover if Telegram proves unreliable | a Telegram notice is seen late, silent or held back (the user at the grooming after R-08: the notices reach them) |
| B-120 | One watchdog per session: the notifier acts only on its own session's watchdog | before the user runs two team sessions at once (no sessions overlapped in R-08's window) |
| B-129 | Re-spike and adopt level 2 of the workflow engine (ADR-35) | a retro after R-09 shows the Lead's share in other changes above 40% with 6 or fewer BUILD calls per maker task group (ADR-35 rule 4 a); then it runs the re-spike. Kept parked at the grooming after R-10 (the count was 6.0 pooled, median 8 per change); the count now runs from the red check to the first full gate, since ADR-35 rule 4's `review diff` marker falls at PROPOSE |
| B-142 | Run the gates on GitHub Actions | the user asks, or the first outside pull request arrives |
| B-157 | Decide which checks travel with the core | an adopting project's first gate run, or a second project adopts the core |
| B-158 | Prune target files an earlier copy left | a re-copy leaves a removed core file behind in a target project |
| B-166 | Integrate tq with the user's Google Calendar (expert, stack evaluator, architect and UX reviewer) | the user asks to prioritize it |
| B-163 | Assess the mutation runs: a dedicated agent or a cheaper model | retro R-11 (parked at the grooming of 2026-12-08) |

## Not yet placed

- B-171 Let the red task take only tests that pass by design: added at close-spec-review-findings-4's VERIFY (small, $2-4, 10-20 min); waits for the next grooming.
- B-172 Add a security architect who enforces a secure development lifecycle: added at the user's request on 2026-12-09 (large, $20-40, 55-110 min); waits for the next grooming, and comes before B-166 or B-142 is proposed.
- B-173 A bare "start" offers a choice of what to start next: added at the user's request on 2026-12-09 (small, $4-8, 10-20 min); waits for the next grooming.
- B-174 A failing QA scenario run by ID shows what differed: added at qa-exact-clock's VERIFY (small, $3-6, 10-20 min); waits for the next grooming.
- B-175 QA scenarios for the other exact-time rules `@clock` can now pin: added at qa-exact-clock's VERIFY (small, $1-3, 5-10 min); waits for the next grooming.

## Changes to this plan

Older entries are in the git history of this file.

- 2026-12-09, CLOSE of qa-exact-clock: done (958d3a1, $11.12, 28 min, against $6-9 and 10-20 min); B-174 and B-175 added under Not yet placed at its VERIFY; with 5 items unplaced a grooming is due; add-performance-review next.
- 2026-12-09, CLOSE of close-spec-review-findings-4: done (796ea01, $9.56, 18 min, against $7-12 and 10-25 min); B-171 added under Not yet placed at its VERIFY; improve-user-interviews next.
- 2026-12-09, CLOSE of improve-user-interviews: done (6299365, $4.33, 8 min, against $5-10 and 5-15 min); no new backlog items; split-lead-share-kpi next.
- 2026-12-09, split-lead-share-kpi done in the light lane (fcd9210): the wave tables gained a Kind column (team or other); no new backlog items; settle-guard-prompt-words next.
- 2026-12-09, settle-guard-prompt-words done in the light lane (e2f708a): the phase guard reads "accept" and "apply" anywhere but in a question or after a negation, ignores harness messages and subagent calls, and expands a verify task's shell variables; no new backlog items; write-qa-log-heading next.
- 2026-12-09, write-qa-log-heading done in the light lane (396b674): `qa-start` writes the QA run log's heading and `qa-end` checks the log; no new backlog items; wave 13 is done and its rows moved to Done; qa-exact-clock next.
- 2026-12-09, the user's request: B-156 (add-performance-review) also evaluates each agent's trajectories, how it reasons to its results, to find glitches and inefficiencies; its estimate rises from $17-33 and 45-90 min to $20-40 and 55-110 min.
- 2026-12-09, B-172 (a security architect) added under Not yet placed at the user's request; the plan's order is unchanged.
- 2026-12-09, B-173 (a bare "start" offers a choice of what to start next) added under Not yet placed at the user's request during qa-exact-clock; with 3 items unplaced, a grooming is due after its CLOSE.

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
| add-task-notifications | 2026-11-30 | f072391 | B-70, B-07 |
| delete-real-data-guard | 2026-11-30 | 9df6c09 | B-91 |
| settle-database-failures | 2026-11-30 | a0ff641 | B-68, B-71, B-85 |
| speed-up-test-suite | 2026-11-30 | 1b93b3f | B-78, B-79, B-80, B-81, B-97 |
| slim-test-layers | 2026-11-30 | 5b4a18d | B-75, B-82, B-83 |
| tidy-test-support | 2026-11-30 | 441ca93 | B-77, B-48, B-96, B-100 |
| improve-qa-runner | 2026-11-30 | 20d1b1f | B-92 |
| polish-cli-wording | 2026-12-01 | dd2d857 | B-93, B-61, B-63, B-86, B-99 |
| reschedule-and-duplicate | 2026-12-01 | f5a7eb3 | B-95 |
| close-spec-gaps | 2026-12-02 | 3415732 | B-69, B-102 |
| check-hook-startup | 2026-12-02 | 4221ef1 | B-103 |
| polish-task-id-form | 2026-12-02 | f93b586 | B-105, B-104, B-108 |
| split-due-expressions | 2026-12-02 | 5be8f01 | B-01 |
| choose-notification-channel | 2026-12-02 | 64e0619 | B-109 |
| decide-engine-level-2 | 2026-12-04 | 0d59c7a | B-73 |
| speed-up-qa | 2026-12-02 | d36eb07 | B-110, B-111 |
| close-spec-review-findings | 2026-12-02 | bca907c | B-119 |
| build-notifier | 2026-12-02 | 1d1c5b5 | B-112 |
| lessons-into-skills | 2026-12-02 | bbd6615 | B-107 |
| add-devops-engineer | 2026-12-02 | 5914d7e | B-106, B-90 |
| fix-red-and-guard-commands | 2026-12-02 | 25a544e | B-94, B-84 |
| shorten-lock-waits | 2026-12-03 | c6a02af | B-118 |
| delegate-lead-drafting | 2026-12-04 | af925a7 | B-128 |
| close-spec-review-findings-2 | 2026-12-04 | d7f8de3 | B-131 |
| show-red-import-error | 2026-12-04 | e2197c3 | B-122 |
| trim-review-diff | 2026-12-04 | 22008f8 | B-127 |
| warn-unread-transcripts | 2026-12-04 | 5af06a9 | B-130 |
| move-tests-into-areas | 2026-12-04 | dc47419 | B-123, B-126 |
| fix-racy-review-diff-test | 2026-12-04 | 6f51d99 | B-136 |
| narrow-architecture-trigger | 2026-12-04 | 3338d72 | B-135 |
| split-test-sets | 2026-12-05 | 7090380 | B-98 |
| notebook-analytics | 2026-12-03 | 7303a70 | B-114 |
| add-team-kpis | 2026-12-03 | 618092a | B-117, B-124 |
| separate-team-core | 2026-12-05 | 51cd43e | B-121, B-133, B-138 |
| move-team-records | 2026-12-05 | 33a24d2 | B-45 |
| move-team-scripts | 2026-12-07 | 080cfce | B-139 |
| publish-on-github | 2026-12-07 | 24e7191 | B-113 |
| keep-tests-off-real-records | 2026-12-07 | fc5d6ae | B-140 |
| fix-kernel-test-timeouts | 2026-12-07 | b458765 | B-137 |
| print-retro-figures | 2026-12-07 | ccb5a56 | B-141 |
| research-team-skills | 2026-12-07 | 7bc0630 | B-143 |
| close-spec-review-findings-3 | 2026-12-07 | 7d21c0a | B-154 |
| add-skill-authoring-skill | 2026-12-07 | 95de742 | B-144 |
| add-subject-matter-expert | 2026-12-07 | 4d25dad | B-155 |
| add-team-adoption-skill | 2026-12-07 | 40853f7 | B-145 |
| split-change-lifecycle | 2026-12-08 | 4d657a2 | B-146, B-149 |
| check-skill-standard | 2026-12-08 | 113adf6 | B-147 |
| calibrate-estimates | 2026-12-08 | 1345abc | B-148 |
| offload-verify-checks | 2026-12-08 | a6b854c | B-161 |
| tune-team-skills | 2026-12-08 | 9aa1b1c | B-150, B-151, B-152 |
| research-debugging-skill | 2026-12-08 | 09c8582 | B-153 |
| close-spec-review-findings-4 | 2026-12-09 | 796ea01 | B-169 |
| improve-user-interviews | 2026-12-09 | 6299365 | B-164 |
| split-lead-share-kpi | 2026-12-09 | fcd9210 | B-162 |
| settle-guard-prompt-words | 2026-12-09 | e2f708a | B-159 |
| write-qa-log-heading | 2026-12-09 | 396b674 | B-160 |
