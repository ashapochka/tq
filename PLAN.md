# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-11, at the grooming after the run of three changes.

## At a glance

- **In progress:** accept-one-digit-date-parts; then classify-wrapped-calls, apply-retro-12-proposals, add-security-architect (a run chosen on 2026-12-11).
- **Next:** none.
- **To do:** 4 changes, $41-87 and 130-255 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 14 items (B-115, B-116, B-120, B-129, B-142, B-157, B-158, B-166, B-175, B-184, B-185, B-191, B-197, B-207), each until its own condition (see Parked). **Not yet placed:** B-210, B-211, B-212.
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

## Wave 23: one-digit date parts

Product first (L-46); it reverses no decision and matches the one-digit hour already accepted.

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 76 | accept-one-digit-date-parts | B-208 | in progress (2026-12-11) | small | other | 5-12 | 20-35 | A one-digit month and day after a four-digit year is read: `2027.1.31`, `2027-1-31`, `2027/1/31`; dates without a four-digit year first stay refused |

## Wave 24: wrapped calls (light lane)

Before the next retro reads the Lead's call kinds.

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 77 | classify-wrapped-calls | B-209 | planned | small | team | 2-5 | 10-20 | The cost tools file a call written `uv run rtk pytest` or `uv run rtk ruff` under the kind of the command it wraps |

## Wave 25: the R-12 performance review's proposals

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 78 | apply-retro-12-proposals | B-200, B-201, B-202, B-203, B-204, B-205 | planned | medium | team | 14-30 | 45-90 | The agent-file and skill lines the R-12 review accepted (test, devops, QA, code-review, spec and UX reviewers, the prompt auditor, the drafter, and the Lead's lifecycle rules) |

## Wave 26: the security architect

Large harness work last, as approved at the grooming of 2026-12-09.

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 79 | add-security-architect | B-172 | planned | large | team | 20-40 | 55-110 | A security architect reviews the project's security and privacy on a cadence and enforces a secure development lifecycle |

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
| B-197 | Let the user set a numeric date order, so `25/11` is read rather than refused | the user asks for day-first or month-first date entry, or another feature needs a user settings file first (the user at the grooming of 2026-12-11, answer 4a); it would be tq's first user setting, so re-estimate it then |
| B-207 | Accept the Hungarian year-first date, `2027. 01. 31.` | the user lifts the decision of 2026-12-11 (answer 3a) to refuse the spaced form, a real user or a QA pass types it, or tq gains a date-format setting (B-197); then merged into one change with any open B-208 work, since only the two together read the Korean `2027. 1. 31.` |

## Not yet placed

- B-210 Accept a one-digit minute, `9:5` as 09:05 (small, $4-9, 15-30 min)
- B-211 The title hint after a refused due text that was one quoted word (small, $3-7, 15-30 min)
- B-212 A G1 notice in a picked run holds BUILD until the user's "apply" (small, $2-5, 10-20 min)

## Changes to this plan

Older entries are in the git history of this file.

- 2026-12-11, a run chosen: tidy-team-times-tests, merge-equal-steps, tidy-records-tests, tidy-due-tests, fix-notebook-kernel-flake (wave 20's light lane). Its interview: no spending cap; push each change as it closes; B-189's fallback, when no single cause shows, is to serialize the kernel tests. explain-numeric-date-refusal goes back to `planned` until the run ends.
- 2026-12-11, tidy-team-times-tests done in the light lane (9a6efba); merge-equal-steps starts.
- 2026-12-11, merge-equal-steps done in the light lane (fba7e49); tidy-records-tests starts.
- 2026-12-11, tidy-records-tests done in the light lane (08fc09e); tidy-due-tests starts.
- 2026-12-11, tidy-due-tests done in the light lane (415208b); fix-notebook-kernel-flake starts, the run's last.
- 2026-12-11, fix-notebook-kernel-flake done in the light lane (ecc8882), the chosen run's last change; explain-numeric-date-refusal is next. No ritual is due (6 archives since the last retro, 2 since the last whole-spec review, nothing unplaced).
- 2026-12-11, a run chosen: explain-numeric-date-refusal, place-show-and-watch-scenarios, add-root-cause-method, offload-light-lane-verify, raise-python-floor. Its interview: no spending cap; push each change as it closes; B-196's example is the next 31 January, computed; B-195's scenario states today's behavior. explain-numeric-date-refusal starts. Its expert's spec check proposes B-197 (a numeric date order setting) and its demo check B-198 (year-first dates with dots): both wait unplaced.
- 2026-12-11, explain-numeric-date-refusal done (53facc5), the run's first change; place-show-and-watch-scenarios starts. B-197 and B-198 wait unplaced (2 items; a grooming falls due at 3).
- 2026-12-11, place-show-and-watch-scenarios done (b142683), the run's second change; add-root-cause-method starts. No backlog item added; B-197 and B-198 still wait unplaced (2 items).
- 2026-12-11, add-root-cause-method done (510b4ab), the run's third change; offload-light-lane-verify starts. No backlog item added; B-197 and B-198 still wait unplaced (2 items).
- 2026-12-11, offload-light-lane-verify done (094d7a9), the run's fourth change; wave 19 is done and moves to Done; raise-python-floor starts (the run's last, light lane). No backlog item added; B-197 and B-198 still wait unplaced (2 items).
- 2026-12-11, raise-python-floor done in the light lane (ef5def8), the run's last change; wave 20 is done and moves to Done; the run of five ends; add-security-architect is next (wave 21). No backlog item added; B-197 and B-198 still wait unplaced (2 items). The retro is due (10 archives not covered) and runs next, ending with a grooming.
- 2026-12-11, grooming after retro R-12 (approved): B-199 to B-206 from the retro placed in waves 22 and 23, B-198 first as the product change, B-172 moved to wave 24, B-197 parked; the user's answers: widen the guards for a leading `rtk` (1a), the spec reviewer's tier stays opus/medium (2a), accept the dotted year-first date and refuse a trailing dot and the spaced form (3a), park B-197 (4a).
- 2026-12-11, a run chosen: accept-dotted-year-dates, accept-rtk-prefix, time-resumed-runs (waves 21 and 22). accept-dotted-year-dates starts.
- 2026-12-11, accept-dotted-year-dates done (7324647); wave 21 done. accept-rtk-prefix starts.
- 2026-12-11, accept-rtk-prefix done (53bfeab) in the light lane; it added B-209 (unplaced: B-207, B-208, B-209, so a grooming falls due after the run). time-resumed-runs starts, the run's last.
- 2026-12-11, time-resumed-runs done (5d64624) in the light lane; wave 22 done; the run ends. apply-retro-12-proposals is next. B-207, B-208 and B-209 wait unplaced (3 items: a grooming is due).
- 2026-12-11, grooming after the run (B-207, B-208, B-209 unplaced): B-208 placed as accept-one-digit-date-parts (wave 23, estimate raised from $4-9 after accept-dotted-year-dates cost $15.45); B-209 as classify-wrapped-calls (wave 24, light lane); B-207 parked: the user kept the decision of 2026-12-11 to refuse the spaced Hungarian form (the expert agreed).
- 2026-12-11, a run chosen: accept-one-digit-date-parts, classify-wrapped-calls, apply-retro-12-proposals, add-security-architect (waves 23 to 26). Its interview: no spending cap; push each change as it closes; mixed digit widths accepted (`2027-01-5`); the forms list says "leading zeros optional" with the example `2027.1.31 9:00`; the security architect works from OWASP ASVS, the OWASP Top 10, CWE Top 25, the OWASP Top 10 for LLM applications, NIST SSDF and LINDDUN, reviews at every retro and before a change that adds network access, a secret or a dependency, runs read-only exercises and throwaway-database probes, holds a change's G2 on a blocker (the phase guard refuses the archive), sits at opus / medium, and brings a secret scanner into the gates (`/stack` picks it; tracked files at every gate, the whole history once at the first review). accept-one-digit-date-parts starts.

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
| review-test-parametrization | 2026-12-09 | 2722b05 | B-165 |
| regroup-spec-requirements | 2026-12-10 | dce8aef | B-170, B-132, B-192 |
| clarify-spec-wording | 2026-12-10 | 04ef225 | B-193 |
| explain-numeric-date-refusal | 2026-12-11 | 53facc5 | B-196 |
| place-show-and-watch-scenarios | 2026-12-11 | b142683 | B-194, B-195 |
| add-root-cause-method | 2026-12-11 | 510b4ab | B-167 |
| offload-light-lane-verify | 2026-12-11 | 094d7a9 | B-178 |
| tidy-team-times-tests | 2026-12-11 | 9a6efba | B-180 |
| merge-equal-steps | 2026-12-11 | fba7e49 | B-181 |
| tidy-records-tests | 2026-12-11 | 08fc09e | B-182 |
| tidy-due-tests | 2026-12-11 | 415208b | B-183 |
| fix-notebook-kernel-flake | 2026-12-11 | ecc8882 | B-189 |
| raise-python-floor | 2026-12-11 | ef5def8 | B-190 |
| accept-dotted-year-dates | 2026-12-11 | 7324647 | B-198 |
| accept-rtk-prefix | 2026-12-11 | 53bfeab | B-199 |
| time-resumed-runs | 2026-12-11 | 5d64624 | B-206 |
