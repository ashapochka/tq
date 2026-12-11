# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-10, at the grooming after clarify-spec-wording.

## At a glance

- **In progress:** explain-numeric-date-refusal; then place-show-and-watch-scenarios, add-root-cause-method, offload-light-lane-verify, raise-python-floor (a run chosen on 2026-12-11).
- **Next:** place-show-and-watch-scenarios (wave 19), after the run's first change.
- **To do:** 6 changes, $38-79 and 115-225 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 12 items (B-115, B-116, B-120, B-129, B-142, B-157, B-158, B-166, B-175, B-184, B-185, B-191), each until its own condition (see Parked). **Not yet placed:** 2 items (B-197, B-198).
- **Watch:** the Lead's share at R-11 (window 59-66) was 83% in team changes (target at most 70%) and 61% in other changes (target at most 40%); the team figure is inflated by shared sessions (B-177). The
  gate's `pytest --cov` run has a median of about 39 s since notebook-analytics (+7.0 s
  for the notebook kernel tests, accepted; B-123, B-98 and split-test-sets answer it). On
  2026-12-11 the same run took 75-95 s from mid-run on, at HEAD too (a load on the
  machine, not a change; the first gates that day took 39-41 s).
  The kernel tests sum to 21.7 s at R-11 (-5.4 s since R-10). A narrowed run (`run_gates.py --changed`, ADR-36) takes about 25 s for product only,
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

## Wave 19: spec moves, the debugging method, the light lane's checks and the test review

The order was approved at the grooming of 2026-12-09, after retro R-11: the order approved on 2026-12-08 is kept; B-178 follows the other skill edit. The grooming of 2026-12-10 put the product change B-196 first, then the two spec gaps B-194 and B-195.

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 69 | regroup-spec-requirements | B-170, B-132, B-192 | done (2026-12-10, dce8aef) | small | other | 5-11 | 15-30 | Each moved requirement gets one home |
| 82 | clarify-spec-wording | B-193 | done (2026-12-10, 04ef225) | small | other | 5-12 | 20-40 | Six spec wordings a test could read two ways get one meaning, checked against tq's behavior |
| 83 | explain-numeric-date-refusal | B-196 | in progress (2026-12-11) | medium | other | 7-13 | 20-40 | The error for a numeric date without its year first states tq's rule, true for `25/11` too, with an example no refused input can be read as |
| 84 | place-show-and-watch-scenarios | B-194, B-195 | planned | small | other | 4-10 | 20-40 | The ID form's unknown-ID scenario sits under the requirement that states it, and a running `tq watch` whose reader goes away has a scenario |
| 70 | add-root-cause-method | B-167 | planned | small | team | 5-10 | 5-10 | `tdd-red-green` gets a short method for finding a defect's cause; `exploratory-testing` shrinks repros by halves |
| 71 | offload-light-lane-verify | B-178 | planned | small | team | 4-8 | 10-20 | The light lane runs the reviewer's mutations on the sonnet runner and sends its fix rounds to the maker, off the Lead |
| 72 | review-test-parametrization | B-165 | done (2026-12-09, 2722b05) | medium | other | 9-21 | 20-30 | A review of the tests for data-driven parametrization, with a proposal and one pilot file rewritten |

## Wave 20: test tidying

The order was approved at the grooming of 2026-12-09, after review-test-parametrization: the user chose the light lane for these test-only changes; each dropped row has its proving mutation in docs/reviews/test-suite/2026-12-09-cuts.md. A light-lane wave: a small tooling fix with no product behavior and no spec skips PROPOSE, G1 and QA. The grooming of 2026-12-10 added B-189 and B-190 to the light lane.

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 75 | tidy-team-times-tests | B-180 | done (2026-12-11, 9a6efba) | small | other | 4-8 | 15-25 | The team-times tests drop the command-kind rows that `test_kinds.py` already holds and share their setup |
| 76 | merge-equal-steps | B-181 | done (2026-12-11, fba7e49) | small | other | 3-6 | 10-20 | Gherkin step functions with equal bodies share one function; every step text stays |
| 77 | tidy-records-tests | B-182 | done (2026-12-11, 08fc09e) | small | other | 3-6 | 10-20 | The records tests share one `broken()` helper that fails a row whose edit changed nothing |
| 78 | tidy-due-tests | B-183 | done (2026-12-11, 415208b) | small | other | 2-5 | 10-20 | The due-date tests merge near-copies into their tables |
| 85 | fix-notebook-kernel-flake | B-189 | done (2026-12-11, ecc8882) | small | other | 2-5 | 15-30 | The notebook runner's kernel tests survive a parallel full gate |
| 86 | raise-python-floor | B-190 | planned | small | other | 2-4 | 10-15 | The Python floor rises to 3.13, the gate's Python: `requires-python` and mypy's target, with an ADR-22 note |

## Wave 21: the security architect

The order was approved at the grooming of 2026-12-09: large harness work last, and before B-166 or B-142 is proposed (its own trigger).

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 73 | add-security-architect | B-172 | planned | large | team | 20-40 | 55-110 | A security architect reviews the project's security and privacy on a cadence and enforces a secure development lifecycle |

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
| B-175 | QA scenarios for the other exact-time rules `@clock` can now pin | the next QA pass on a change that touches due times, rescheduling or the list's overdue marking (written there for about $1-3) |
| B-184 | Write the unknown-ID refusals as two Scenario Outlines (a spec change; P-6) | a change touches ID parsing or adds a command that takes IDs (medium, $6-12, 20-40 min) |
| B-185 | An ids fitness test for the parametrized tests (P-8) | a failing test id in a gate log cannot be traced to its row without reading the table (small, $3-6, 15-30 min) |
| B-191 | Weigh a complexity cap by the standard definition beside ruff's C901 | the first retro whose window holds 10 or more code metrics rows written at CLOSE (small, $3-7, 10-25 min) |

## Not yet placed

- B-197: let the user set a numeric date order, so `25/11` is read rather than refused (medium, $8-16, 30-60 min).
- B-198: accept a year-first date written with dots, `2027.01.31` (small, $3-7, 15-30 min).

## Changes to this plan

Older entries are in the git history of this file.

- 2026-12-10, guard-accepts-picked-run done in the light lane (4ef6017); red-accepts-passing-only is next. B-189's trigger fired at its first full gate (the notebook kernel tests' flake again): it waits unplaced for the next grooming.
- 2026-12-10, a run chosen: red-accepts-passing-only, show-qa-fail-diff, fix-watch-e2e-timeout, kpis-missing-change-hint. red-accepts-passing-only done in the light lane (053abfb); B-190 (no gate runs on the Python floor) waits unplaced for the next grooming.
- 2026-12-10, show-qa-fail-diff done in the light lane (4eadbe4); fix-watch-e2e-timeout starts.
- 2026-12-10, fix-watch-e2e-timeout done in the light lane (20745dd); kpis-missing-change-hint starts.
- 2026-12-10, kpis-missing-change-hint done in the light lane (51db9e2), the run's last; wave 17 is done and its rows moved to the Done table; add-code-metrics is next. B-189 seen again (a kernel start that hung 300 s).
- 2026-12-10, add-code-metrics done (f7a6652); wave 18 is done and its rows moved to the Done table; regroup-spec-requirements is next.
- 2026-12-10, the whole-spec review (`docs/reviews/spec-review/2026-12-10-all.md`): F-03, F-04 and F-09 join regroup-spec-requirements as B-192 (its estimate revised to $5-11, 15-30 min); the other six become clarify-spec-wording (B-193), placed right after it. The user's choice.
- 2026-12-10, a run chosen: regroup-spec-requirements, then clarify-spec-wording. The spec review of regroup-spec-requirements defers F-03 (B-194) and F-06 (B-195); they wait unplaced, so 4 items wait and a grooming falls due after the run.
- 2026-12-10, regroup-spec-requirements done (dce8aef); clarify-spec-wording is next, the run's second change. B-189 seen again (a coverage miss in a full gate).
- 2026-12-10, clarify-spec-wording done (04ef225), the chosen run's last change; B-196 (the `25/11` error message, from its code review) waits unplaced; a grooming is due.
- 2026-12-10, grooming after the chosen run: B-196 (product) placed first in wave 19, B-194 and B-195 together after it; B-189 and B-190 added to wave 20's light lane. The user chose to raise the Python floor to 3.13 (B-190) rather than add a gate step on 3.11.
- 2026-12-11, a run chosen: tidy-team-times-tests, merge-equal-steps, tidy-records-tests, tidy-due-tests, fix-notebook-kernel-flake (wave 20's light lane). Its interview: no spending cap; push each change as it closes; B-189's fallback, when no single cause shows, is to serialize the kernel tests. explain-numeric-date-refusal goes back to `planned` until the run ends.
- 2026-12-11, tidy-team-times-tests done in the light lane (9a6efba); merge-equal-steps starts.
- 2026-12-11, merge-equal-steps done in the light lane (fba7e49); tidy-records-tests starts.
- 2026-12-11, tidy-records-tests done in the light lane (08fc09e); tidy-due-tests starts.
- 2026-12-11, tidy-due-tests done in the light lane (415208b); fix-notebook-kernel-flake starts, the run's last.
- 2026-12-11, fix-notebook-kernel-flake done in the light lane (ecc8882), the chosen run's last change; explain-numeric-date-refusal is next. No ritual is due (6 archives since the last retro, 2 since the last whole-spec review, nothing unplaced).
- 2026-12-11, a run chosen: explain-numeric-date-refusal, place-show-and-watch-scenarios, add-root-cause-method, offload-light-lane-verify, raise-python-floor. Its interview: no spending cap; push each change as it closes; B-196's example is the next 31 January, computed; B-195's scenario states today's behavior. explain-numeric-date-refusal starts. Its expert's spec check proposes B-197 (a numeric date order setting) and its demo check B-198 (year-first dates with dots): both wait unplaced.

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
| qa-exact-clock | 2026-12-09 | 958d3a1 | B-134 |
| choose-what-to-start | 2026-12-09 | d4aae82 | B-173 |
| charge-own-session-share | 2026-12-09 | 2cf7f36 | B-177 |
| tidy-guard-tests | 2026-12-09 | c8d2257 | B-179 |
| add-performance-review | 2026-12-09 | 3e2f40d | B-156 |
| guard-accepts-picked-run | 2026-12-10 | 4ef6017 | B-188 |
| red-accepts-passing-only | 2026-12-10 | 053abfb | B-171 |
| show-qa-fail-diff | 2026-12-10 | 4eadbe4 | B-174 |
| fix-watch-e2e-timeout | 2026-12-10 | 20745dd | B-176 |
| kpis-missing-change-hint | 2026-12-10 | 51db9e2 | B-187 |
| add-code-metrics | 2026-12-10 | f7a6652 | B-186 |
