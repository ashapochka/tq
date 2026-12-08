# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-08, at the grooming after retro R-10.

## At a glance

- **In progress:** research-debugging-skill (wave 12).
- **Next:** the grooming that is due (5 items wait unplaced), after this change, up to its plan brief (L-70).
- **To do:** 6 changes, $45-89 and 186-372 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 9 items (B-115, B-116, B-120, B-129, B-132, B-142, B-157, B-158, B-166), each until its own condition (see Parked). **Not yet placed:** 5 items (B-163, B-164, B-165, B-167, B-168); a grooming is due (3 or more waiting) and runs after the run's fourth CLOSE (L-70).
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

## Wave 12: the team's skills, from the research

The user set this order at research-team-skills' G2: the two new skills first (with the subject matter expert, added by the user on 2026-12-07, right after the first), then the research's seven proposals in rank order, then the debugging research.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 48 | add-skill-authoring-skill | B-144 | done (2026-12-07, 95de742) | medium | 10-21 | 40-80 | A skill for writing skills, agents and commands to the standard, evals first |
| 49 | add-subject-matter-expert | B-155 | done (2026-12-07, 4d25dad) | large | 25-50 | 100-200 | A reusable subject matter expert agent that consults on the product's features, with domain skills on scheduling, task management, notifications and the market, written evals first |
| 50 | add-team-adoption-skill | B-145 | done (2026-12-07, 40853f7) | large | 25-50 | 110-220 | A skill that walks a new project through adopting the team core, and a core command that copies it (ADR-41) |
| 51 | split-change-lifecycle | B-146, B-149 | done (2026-12-08, 4d657a2) | large | 45-80 | 150-270 | change-lifecycle's core within what a compaction keeps (about 5,000 tokens), each phase in a file of its own, a hook that holds a phase until its file is read, with a trial eval of old against new |
| 52 | check-skill-standard | B-147 | done (2026-12-08, 113adf6) | small | 3-6 | 15-30 | The skill test checks the standard's size and description limits; mutation-spot-check's description says when |
| 53 | calibrate-estimates | B-148 | done (2026-12-08, 1345abc) | medium | 6-12 | 30-60 | The retro counts estimate misses and corrects the ranges' bias |
| 54 | offload-verify-checks | B-161 | done (2026-12-08, a6b854c) | small | 5-9 | 10-15 | A sonnet run in an isolated worktree runs VERIFY's mutation checks, and the drafter returns the fix text of findings on skill text, so the Lead's VERIFY share falls |
| 55 | tune-team-skills | B-150, B-151, B-152 | done (2026-12-08, 9aa1b1c) | small | 5-7 | 5-15 | Three small skill edits: no replacing internals in tests, skill costs at the retro, SFDPOT in QA |
| 56 | research-debugging-skill | B-153 | in progress (2026-12-08) | small | 4-7 | 6-12 | A sourced look at debugging skills, ending in a proposal |

## Wave 13: light lane, the Lead's KPI and two guard fixes

Placed at the grooming after retro R-10: three small light-lane fixes that run before the QA clock.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 57 | split-lead-share-kpi | B-162 | planned | small | 6-12 | 30-60 | The Lead's-share KPI measured per kind of change: at most 70% for team-improvement changes, at most 40% for product and other changes |
| 58 | settle-guard-prompt-words | B-159 | planned | small | 3-6 | 20-40 | The phase guard reads only the user's own words and counts only the Lead's calls |
| 59 | write-qa-log-heading | B-160 | planned | small | 3-6 | 20-40 | The workflow writes the QA run log's heading, so it cannot break the run-log check |

## Wave 14: the QA clock and the performance review

Placed at the grooming of 2026-12-07: the QA clock first (product time rules), then the performance review, which reads the evidence wave 12's calibrate-estimates and tune-team-skills add.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 60 | qa-exact-clock | B-134 | planned | small | 4-8 | 20-40 | The QA runner sets the clock to an exact instant, so QA can pin the product's time-of-day rules |
| 61 | add-performance-review | B-156 | planned | large | 25-50 | 90-180 | A performance reviewer agent reviews every agent, the Lead and every skill about every 10 changes, with each agent's self-evaluation, tied to the KPIs |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-115 | Answer the team from the phone: replies to a notice reach the Lead | the user asks |
| B-116 | Switch the phone notices to Pushover if Telegram proves unreliable | a Telegram notice is seen late, silent or held back (the user at the grooming after R-08: the notices reach them) |
| B-120 | One watchdog per session: the notifier acts only on its own session's watchdog | before the user runs two team sessions at once (no sessions overlapped in R-08's window) |
| B-129 | Re-spike and adopt level 2 of the workflow engine (ADR-35) | a retro after R-09 shows the lead share above 50% with 6 or fewer BUILD calls per maker task group (ADR-35 rule 4 a); then it runs the re-spike. Kept parked at the grooming after R-10 (the count was 6.0 pooled, median 8 per change); the count now runs from the red check to the first full gate, since ADR-35 rule 4's `review diff` marker falls at PROPOSE |
| B-132 | Move the pipe, time-zone and configuration-file rules out of failure-reporting | a change adds a requirement to the failure-reporting spec, or the user asks |
| B-142 | Run the gates on GitHub Actions | the user asks, or the first outside pull request arrives |
| B-157 | Decide which checks travel with the core | an adopting project's first gate run, or a second project adopts the core |
| B-158 | Prune target files an earlier copy left | a re-copy leaves a removed core file behind in a target project |
| B-166 | Integrate tq with the user's Google Calendar (expert, stack evaluator, architect and UX reviewer) | the user asks to prioritize it |

## Not yet placed

- B-163: assess the mutation runs (a dedicated agent or a cheaper model); at retro R-11.
- B-164: better interviews and questions for the user (brief in, examples, follow-up rounds, readable options); the user's request of 2026-12-08.
- B-165: review the tests for parametrization and data-driven tests (architect, code reviewer, stack evaluator); the user's request of 2026-12-08.
- B-167: a short method in `tdd-red-green` for finding a defect's cause when it is not plain; research-debugging-skill, rank 1.
- B-168: `exploratory-testing` shrinks a repro by halves and reports how often a flaky one fails; research-debugging-skill, rank 2.

## Changes to this plan

Older entries are in the git history of this file.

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
