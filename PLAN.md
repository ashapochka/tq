# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-08, at the grooming after wave 12.

## At a glance

- **In progress:** close-spec-review-findings-4 (wave 13).
- **Next:** improve-user-interviews (wave 13); G1 and G2 are the user's again (L-70 lapsed).
- **To do:** 10 changes, $56-112 and 130-270 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 9 items (B-115, B-116, B-120, B-129, B-142, B-157, B-158, B-163, B-166), each until its own condition (see Parked). **Not yet placed:** 1 item (B-171).
- **Watch:** the Lead's share was 68% at R-10 (64% at R-09; target at most 50% until B-162 splits it: at most 70% for team-improvement changes and at most 40% for the rest, the user's targets at the grooming after R-10). The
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
- Every row not done carries an estimate (L-39) of size, cost and time. Cost and time are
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

## Wave 13: the spec findings, the interviews and the light lane

The order was approved at the grooming of 2026-12-08: product before harness; the interviews early because every question gets easier to read; the older rows' estimates revised by calibrate-estimates' correction (x0.66, x0.50).

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 57 | close-spec-review-findings-4 | B-169 | in progress (2026-12-08) | medium | 7-12 | 10-25 | Scenarios for the 9 findings of the whole-spec review of 2026-12-08, for behavior that already works |
| 58 | improve-user-interviews | B-164 | planned | small | 5-10 | 5-15 | Questions to the user brief them in, give an example per option, ask follow-ups, and put key text in the labels |
| 59 | split-lead-share-kpi | B-162 | planned | small | 4-8 | 15-30 | The Lead's-share KPI measured per kind of change: at most 70% for team-improvement changes, at most 40% for product and other changes |
| 60 | settle-guard-prompt-words | B-159 | planned | small | 2-4 | 10-20 | The phase guard reads only the user's own words and counts only the Lead's calls |
| 61 | write-qa-log-heading | B-160 | planned | small | 2-4 | 10-20 | The workflow writes the QA run log's heading, so it cannot break the run-log check |

## Wave 14: the QA clock and the performance review

The order was approved at the grooming of 2026-12-08: product before harness; the interviews early because every question gets easier to read; the older rows' estimates revised by calibrate-estimates' correction (x0.66, x0.50).

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 62 | qa-exact-clock | B-134 | planned | small | 3-5 | 10-20 | The QA runner sets the clock to an exact instant, so QA can pin the product's time-of-day rules |
| 63 | add-performance-review | B-156 | planned | large | 17-33 | 45-90 | A performance reviewer agent reviews every agent, the Lead and every skill about every 10 changes, with each agent's self-evaluation, tied to the KPIs |

## Wave 15: spec moves, the debugging method and the test review

The order was approved at the grooming of 2026-12-08: product before harness; the interviews early because every question gets easier to read; the older rows' estimates revised by calibrate-estimates' correction (x0.66, x0.50).

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 64 | regroup-spec-requirements | B-170, B-132 | planned | small | 4-9 | 10-20 | Each moved requirement gets one home |
| 65 | add-root-cause-method | B-167 | planned | small | 5-10 | 5-10 | `tdd-red-green` gets a short method for finding a defect's cause; `exploratory-testing` shrinks repros by halves |
| 66 | review-test-parametrization | B-165 | planned | medium | 7-17 | 10-20 | A review of the tests for data-driven parametrization, with a proposal |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-115 | Answer the team from the phone: replies to a notice reach the Lead | the user asks |
| B-116 | Switch the phone notices to Pushover if Telegram proves unreliable | a Telegram notice is seen late, silent or held back (the user at the grooming after R-08: the notices reach them) |
| B-120 | One watchdog per session: the notifier acts only on its own session's watchdog | before the user runs two team sessions at once (no sessions overlapped in R-08's window) |
| B-129 | Re-spike and adopt level 2 of the workflow engine (ADR-35) | a retro after R-09 shows the lead share above 50% with 6 or fewer BUILD calls per maker task group (ADR-35 rule 4 a); then it runs the re-spike. Kept parked at the grooming after R-10 (the count was 6.0 pooled, median 8 per change); the count now runs from the red check to the first full gate, since ADR-35 rule 4's `review diff` marker falls at PROPOSE |
| B-142 | Run the gates on GitHub Actions | the user asks, or the first outside pull request arrives |
| B-157 | Decide which checks travel with the core | an adopting project's first gate run, or a second project adopts the core |
| B-158 | Prune target files an earlier copy left | a re-copy leaves a removed core file behind in a target project |
| B-166 | Integrate tq with the user's Google Calendar (expert, stack evaluator, architect and UX reviewer) | the user asks to prioritize it |
| B-163 | Assess the mutation runs: a dedicated agent or a cheaper model | retro R-11 (parked at the grooming of 2026-12-08) |

## Not yet placed

- B-171 Let the red task take only tests that pass by design: added at close-spec-review-findings-4's VERIFY (small, $2-4, 10-20 min); waits for the next grooming.

## Changes to this plan

Older entries are in the git history of this file.

- 2026-12-08, grooming after wave 12 (the user approved): B-169 and B-170 from the whole-spec review; B-168 merged into B-167; B-132 unparked into regroup-spec-requirements; B-163 parked until R-11; improve-user-interviews second, as the Lead recommended; older estimates revised by the correction.

- 2026-12-08, CLOSE of research-debugging-skill: done (09c8582, $18.09, 12 min, against $4-7 and 6-12 min; the session total holds three changes' work); its proposal added B-167 and B-168 under Not yet placed; wave 12 is done and its rows moved to Done.

- 2026-12-08, INTAKE of research-debugging-skill: in progress; estimate $4-7, 6-12 min (comparables research-team-skills, $9.98 and 18 min for two areas, and check-skill-standard, $6.84 and 14 min, give $6-10 and 12-24 min for one area, corrected by x0.66 and x0.50).

- 2026-12-08, CLOSE of tune-team-skills: done (9aa1b1c, $15.18, 8 min, against $5-7 and 5-15 min; the Lead session also held offload-verify-checks' CLOSE and the whole-spec review); research-debugging-skill next.

- 2026-12-08, INTAKE of tune-team-skills: in progress; estimate $5-7, 5-15 min (comparables check-skill-standard, calibrate-estimates and offload-verify-checks, $7-11 and 8-26 min, corrected by x0.66 and x0.50).

- 2026-12-08, CLOSE of offload-verify-checks: done (a6b854c, $11.33, 8 min, against its estimate of $5-9 and 10-15 min; the Lead session also held calibrate-estimates' CLOSE); tune-team-skills next; VERIFY's mutations now run on sonnet in a worktree (B-163 weighs them at R-11).

- 2026-12-08, INTAKE of offload-verify-checks: in progress; estimate $5-9, 10-15 min, the first made with the Correction line (x0.66, x0.50) from comparables check-skill-standard, calibrate-estimates and add-skill-authoring-skill ($7-13, 15-30 min).

- 2026-12-08, CLOSE of calibrate-estimates: done (1345abc, $9.82, 26 min, against its estimate of $6-12 and 30-60 min); offload-verify-checks next; the first Correction line is cost x0.66, time x0.50 (new estimates from PROPOSE on).

- 2026-12-08, during calibrate-estimates' VERIFY: B-166 added at the user's request and parked until the user asks to prioritize it.

- 2026-12-08, during calibrate-estimates' VERIFY: B-165 added at the user's request, not yet placed; a grooming is now due and waits for the end of the run.

- 2026-12-08, during calibrate-estimates' VERIFY: B-164 added at the user's request, not yet placed.

- 2026-12-08, INTAKE of calibrate-estimates (the unattended run of wave 12, L-70): in progress; estimate raised to $6-12, 30-60 min for the script the user chose at the interview; B-163 added, not yet placed (the user: assess the mutation runs later).

- 2026-12-08, grooming after retro R-10 (approved by the user): B-161 placed in wave 12 after calibrate-estimates (the Lead's share, the KPI missed in every window); a light-lane wave 13 for B-162, B-159 and B-160 before the QA clock, now wave 14; B-129 kept parked; B-162 added at the user's request: "change KPI for Lead percentage to account for changes where the Lead has put up the major effort by necessity (e.g. team improvements) - so for such let's say the KPI is 70%, for the rest is 40% (e.g. product or other changes where agents play major roles and proper delegation is a must)".

- 2026-12-08, CLOSE of check-skill-standard: done (113adf6, $6.84, 14 min, against its estimate of $3-6 and 15-30 min); calibrate-estimates next; B-159 gained a note (the guard did not record a chained verify task run).

- 2026-12-08, CLOSE of split-change-lifecycle: done (4d657a2, $27.56, 59 min, under its estimate of $45-80 and 150-270); check-skill-standard next; B-159 added, not yet placed (the phase guard's prompt hook read a subagent's report as the user's words).

- 2026-12-08, PROPOSE of split-change-lifecycle: in progress; estimate raised to large, $20-40, 80-160 min (the user chose a core within what a compaction keeps, with one file per phase, at the interview); RK-47 added to the risk register.

- 2026-12-08, G1 of split-change-lifecycle (the user's remark): estimate raised to $45-80, 150-270 min for a phase guard hook (L-69, ADR-42 proposed).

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
