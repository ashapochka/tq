# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-07, at the grooming after add-team-adoption-skill's CLOSE.

## At a glance

- **In progress:** split-change-lifecycle (wave 12). **Next:** check-skill-standard (wave 12).
- **To do:** 7 changes, $90-172 and 335-640 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 8 items (B-115, B-116, B-120, B-129, B-132, B-142, B-157, B-158), each until its own condition (see Parked). **Not yet placed:** none.
- **Watch:** the Lead's share has a target, at most 50% (64% at R-09, from 68% in the window before; B-141 measures it by phase for B-129's check at R-10). The
  gate's `pytest --cov` run has a median of about 39 s since notebook-analytics (+7.0 s
  for the notebook kernel tests, accepted; B-123, B-98 and split-test-sets answer it).
  The full gate's pytest took 49.6-56.2 s over seven plain runs on 2026-12-07 (B-140's guard
  about +1.5-2 s; B-137's 10 s cell limit in the timeout test about +5 s, which the user
  allowed under L-66), and one run of 68.3 s after print-retro-figures, to be rechecked at
  R-10. The user accepted the kernel tests' growth of about 9 s from fix-kernel-test-timeouts
  (the timeout test's 10 s cell limit), rechecked at R-10. A narrowed run (`run_gates.py --changed`, ADR-36) takes about 25 s for product only,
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
| 51 | split-change-lifecycle | B-146, B-149 | in progress (2026-12-08) | large | 45-80 | 150-270 | change-lifecycle's core within what a compaction keeps (about 5,000 tokens), each phase in a file of its own, a hook that holds a phase until its file is read, with a trial eval of old against new |
| 52 | check-skill-standard | B-147 | planned | small | 3-6 | 15-30 | The skill test checks the standard's size and description limits; mutation-spot-check's description says when |
| 53 | calibrate-estimates | B-148 | planned | small | 4-8 | 20-40 | The retro counts estimate misses and corrects the ranges' bias |
| 54 | tune-team-skills | B-150, B-151, B-152 | planned | small | 5-12 | 25-50 | Three small skill edits: no replacing internals in tests, skill costs at the retro, SFDPOT in QA |
| 55 | research-debugging-skill | B-153 | planned | small | 4-8 | 15-30 | A sourced look at debugging skills, ending in a proposal |

## Wave 13: the QA clock and the performance review

Placed at the grooming of 2026-12-07: the QA clock first (product time rules), then the performance review, which reads the evidence wave 12's calibrate-estimates and tune-team-skills add.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 56 | qa-exact-clock | B-134 | planned | small | 4-8 | 20-40 | The QA runner sets the clock to an exact instant, so QA can pin the product's time-of-day rules |
| 57 | add-performance-review | B-156 | planned | large | 25-50 | 90-180 | A performance reviewer agent reviews every agent, the Lead and every skill about every 10 changes, with each agent's self-evaluation, tied to the KPIs |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-115 | Answer the team from the phone: replies to a notice reach the Lead | the user asks |
| B-116 | Switch the phone notices to Pushover if Telegram proves unreliable | a Telegram notice is seen late, silent or held back (the user at the grooming after R-08: the notices reach them) |
| B-120 | One watchdog per session: the notifier acts only on its own session's watchdog | before the user runs two team sessions at once (no sessions overlapped in R-08's window) |
| B-129 | Re-spike and adopt level 2 of the workflow engine (ADR-35) | a retro after R-09 shows the lead share above 50% with 6 or fewer BUILD calls per maker task group (ADR-35 rule 4 a); then it runs the re-spike |
| B-132 | Move the pipe, time-zone and configuration-file rules out of failure-reporting | a change adds a requirement to the failure-reporting spec, or the user asks |
| B-142 | Run the gates on GitHub Actions | the user asks, or the first outside pull request arrives |
| B-157 | Decide which checks travel with the core | an adopting project's first gate run, or a second project adopts the core |
| B-158 | Prune target files an earlier copy left | a re-copy leaves a removed core file behind in a target project |

## Not yet placed

None.

## Changes to this plan

Older entries are in the git history of this file.

- 2026-12-08, PROPOSE of split-change-lifecycle: in progress; estimate raised to large, $20-40, 80-160 min (the user chose a core within what a compaction keeps, with one file per phase, at the interview); RK-47 added to the risk register.

- 2026-12-08, G1 of split-change-lifecycle (the user's remark): estimate raised to $45-80, 150-270 min for a phase guard hook (L-69, ADR-42 proposed).

- 2026-12-07, grooming after add-team-adoption-skill: wave 13 added (qa-exact-clock, B-134; add-performance-review, B-156); B-157 and B-158 parked until their own triggers; nothing dropped or merged; the user approved the Lead's order (B-156 after wave 12, B-134 before it).

- 2026-12-07, CLOSE of add-team-adoption-skill: done (40853f7, $28.61, 45 min, inside its cost estimate of $25-50 and under its 110-220 min); split-change-lifecycle next; no new backlog item; a grooming is due (4 items wait unplaced).

- 2026-12-07, PROPOSE of add-team-adoption-skill: in progress; estimate raised to large, $25-50, 110-220 min (the user chose a copy command, skeletons and an estimates boundary at the interview, ADR-41); B-157 and B-158 added, not yet placed.

- 2026-12-07, CLOSE of add-subject-matter-expert: done (4d25dad, $19.04, 24 min, under its estimate of $25-50 and 100-200); add-team-adoption-skill next; no new backlog item; B-145 notes ADR-40's domain-skills step for an adopting project.

- 2026-12-07, PROPOSE of add-subject-matter-expert: in progress; estimate raised to $25-50, 100-200 min (the user added the /consult command, the spec review and the demo feedback at the interview).

- 2026-12-07, CLOSE of add-skill-authoring-skill: done (95de742, $12.51, 20 min, inside its estimate of $10-21 and under 40-80); add-subject-matter-expert next; no new backlog item from the change; B-155 and B-156 were added at the user's requests during it.

- 2026-12-07, add-skill-authoring-skill's VERIFY (the user): B-156 (a performance review of every agent and skill, with a performance reviewer agent) added, not yet placed.

- 2026-12-07, add-skill-authoring-skill's PROPOSE (the user): add-skill-authoring-skill in progress, estimate raised to $10-21, 40-80 min (the self-eval); B-155 (a reusable subject matter expert agent with domain skills) added as add-subject-matter-expert, right after it, to test the new skill on a new agent.

- 2026-12-07, CLOSE of close-spec-review-findings-3: done (7d21c0a, $10.81, 37 min, under its estimate of $12-26 and inside 30-75); wave 11 done; add-skill-authoring-skill next; B-134 unparked to Not yet placed (its condition fired: QA could not pin 'Time of day equal to now'); no new backlog item.

- 2026-12-07, after the whole-spec review (the user): close-spec-review-findings-3 (B-154, F-01 to F-10 of docs/reviews/spec-review/2026-12-07-all.md) placed first as wave 11; the research's skills wave renumbered 12, its order unchanged.

- 2026-12-07, research-team-skills' CLOSE (the user, at G2): research-team-skills done (7bc0630); wave 11 added (renumbered 12 after the whole-spec review) from the research's seven proposals (B-146 to B-152) and three skills the Lead named when asked what is still missing (B-144, B-145, B-153), in the user's order: the skill-authoring skill first (top priority), the adoption skill second (high), then the proposals in rank order, then the debugging research; none parked.

- 2026-12-07, grooming after light-lane wave 9 (the user approved): research-team-skills (B-143) placed as wave 10, next; B-142 parked until the user asks or the first outside pull request arrives; the user accepted the kernel tests' growth of about 9 s (fix-kernel-test-timeouts); the backlog holds no product work and the user named none; nothing dropped or merged.

- 2026-12-07, close of light-lane wave 9 (unattended under L-66): keep-tests-off-real-records (fc5d6ae), fix-kernel-test-timeouts (b458765) and print-retro-figures (ccb5a56) done and pushed; the three cost $17.85 (agents $7.53: 1.44, 1.09 and 5.00; the Lead's session $10.32) against $10-22, and took about 81 minutes against 60-120; no backlog item added; the grooming is due because no planned change is left.

- 2026-12-07, CLOSE of publish-on-github: done (24e7191, $8.51, 28 min, under its estimate of $10-20 and 40-90); the repository is public at https://github.com/ashapochka/tq and the project folder is now ~/prj/tq; keep-tests-off-real-records next; no placements, no revised estimates.

- 2026-12-07, PROPOSE of publish-on-github: in progress; estimate raised to $10-20, 40-90 min (two sessions, the clean-clone gate run, the user's rename in between); B-142 (CI on GitHub Actions, the user's "not now") added, not yet placed.

- 2026-12-07, grooming after retro R-09 (the user approved): B-140, B-137 and B-141 placed as light-lane wave 9 (rows 44 to 46) after publish-on-github, which stays next; the user accepted the kernel tests' growth of about 5 s (14.8 s at R-08, about 20 s on rerun; ADR-33, RK-29), rechecked at R-10; the UX reviewer stays on opus / medium (the user: the down step would put it below opus); nothing dropped, merged or parked.

- 2026-12-07, CLOSE of move-team-scripts: done (080cfce, $30.84, 67 min, under its estimate of $34-60 and 90-180); publish-on-github next; no backlog item added; B-140's trigger fired (the change touched scripts that write run records: agent_costs.py, suite_times.py), so it goes to the grooming after retro R-09, which is due (8 archives).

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
