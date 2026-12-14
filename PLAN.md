# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-14, the grooming after connect-google-calendar.

## At a glance

- **In progress:** none.
- **Next:** add-trace-timing (wave 31).
- **To do:** 8 changes in 7 waves, $63-136 and 245-500 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 23 items (B-115, B-116, B-120, B-129, B-142, B-157, B-158, B-175, B-184, B-185, B-191, B-197, B-207, B-217, B-218, B-219, B-221, B-222, B-223, B-225, B-226, B-227, B-232), each until its own condition (see Parked). **Not yet placed:** none.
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

## Wave 31: trace timing

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 84 | add-trace-timing | B-231, B-229 | next | medium | other | 8-16 | 30-60 | A duration on every exit line, a `start` line for long-running commands and the local UTC offset in the trace, so the first sync failures leave timing in it; `TQ_TRACE=true` and `false` accepted as git does |

## Wave 32: Google Calendar: connect texts

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 85 | refine-calendar-connect | B-236 | planned | small | other | 5-10 | 20-40 | A pasted address from an earlier sign-in is refused, tq says so, asks again and keeps waiting; the no-client refusal names the program once (`tq: No Google client is set up yet. …`) |

## Wave 33: QA file directive (light lane)

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 86 | add-qa-file-directive | B-234 | planned | small | team | 4-9 | 20-40 | A QA runner directive that writes a file into the scenario's throwaway folder, so sync's QA can test the sign-in black-box with a fake client file |

## Wave 34: Google Calendar: sync

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 87 | sync-google-calendar | B-224, B-233 | planned | medium | other | 23-52 | 75-160 | `cli/calendar.py` split first (B-233); `tq calendar sync` (ADR-47): the one-way push of the open tasks with a due time, the stateless reconcile, the lifecycle results, and the README's "what is sent" lines; an ended sign-in (Google's `invalid_grant`) told as "run tq calendar connect again" |

## Wave 35: Google Calendar: status

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 88 | add-calendar-status | B-235 | planned | small | other | 8-16 | 30-60 | A read-only `tq calendar status` (not connected / connected with a reachable calendar / sign-in ended, run connect / calendar gone / Google unreachable), a nonzero exit when not usable, a hint when the app is likely in Testing; it changes nothing |

## Wave 36: spec coverage

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 89 | tighten-spec-coverage | B-216, B-228 | planned | medium | other | 11-23 | 50-100 | The seven findings of the whole-spec review of 2026-12-13: scenarios for the SHALL clauses no scenario tests, one rule reference fixed, one requirement moved, one phrase reworded; and a test that fails when main's flush before the trace line is removed |

## Wave 37: plan test and review records (light lane)

| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 90 | allow-plan-with-no-next | B-214 | planned | small | team | 2-5 | 10-20 | The plan test accepts the plan a CLOSE writes when the last planned wave ends |
| 91 | keep-home-paths-out-of-reviews | B-213 | planned | small | team | 2-5 | 10-20 | No home-folder path in the committed review records, and a records test that refuses one |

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
| B-175 | QA scenarios for the other exact-time rules `@clock` can now pin | the next QA pass on a change that touches due times, rescheduling or the list's overdue marking (written there for about $1-3) |
| B-184 | Write the unknown-ID refusals as two Scenario Outlines (a spec change; P-6) | a change touches ID parsing or adds a command that takes IDs (medium, $6-12, 20-40 min) |
| B-185 | An ids fitness test for the parametrized tests (P-8) | a failing test id in a gate log cannot be traced to its row without reading the table (small, $3-6, 15-30 min) |
| B-191 | Weigh a complexity cap by the standard definition beside ruff's C901 | the first retro whose window holds 10 or more code metrics rows written at CLOSE (small, $3-7, 10-25 min) |
| B-197 | Let the user set a numeric date order, so `25/11` is read rather than refused | the user asks for day-first or month-first date entry, or another feature needs a user settings file first (the user at the grooming of 2026-12-11, answer 4a); it would be tq's first user setting, so re-estimate it then |
| B-207 | Accept the Hungarian year-first date, `2027. 01. 31.` | the user lifts the decision of 2026-12-11 (answer 3a) to refuse the spaced form, a real user or a QA pass types it, or tq gains a date-format setting (B-197); then merged into one change with any open B-208 work, since only the two together read the Korean `2027. 1. 31.` |
| B-217 | No title advice after a due value given as one quoted argument | a user or a QA pass meets the title advice after a quoted due value the plain-word rule does not catch (small, $3-7, 15-30 min) |
| B-218 | A partly read refusal names the first word that did not read, with the reason when known | a QA pass or the user reports a refusal whose broken part was hard to spot, or another change touches the partly read refusal (small, $4-9, 15-30 min) |
| B-219 | Title advice for a title whose every word holds a digit, such as `1:1` or `Q4` | a user or a QA pass meets a refusal with no title advice for such a title, or a later change works on the title advice (small, $4-9, 15-30 min) |
| B-221 | All-day events for date-only tasks in Google Calendar | the user asks for date-only tasks as all-day events (they chose 09:00 events for now, answer 2a of investigate-google-calendar), after sync-google-calendar |
| B-222 | Show Google Calendar events in tq, read-only | the user wants their meetings shown in tq beside their tasks |
| B-223 | A smoother `tq calendar connect` | the paste step of connect proves confusing in use or review, or the user asks to skip it |
| B-225 | Sync the calendar by itself | the user finds their calendar stale because a sync was forgotten (ADR-47 keeps sync manual for now) |
| B-226 | More in the trace for an agent: the usage message (the refused option name only) and a session label (small, $4-9, 15-30 min) | an agent cannot tell which option a usage error refused, or cannot use its own `TQ_TRACE` path for its session |
| B-227 | Easier trace reading: where the trace goes and the IDs a command acted on (small, $4-9, 15-30 min) | a session cannot find the trace or needs to link an `add` to a later command |
| B-232 | Reuse a reachable tq calendar on a first connect: keep the calendar ID where it survives a damaged credentials file and try it first (small, $4-9, 20-40 min) | a user meets a duplicate "tq" calendar after sync-google-calendar ships (listing calendars needs a scope wider than `calendar.app.created`, so a lookup is out) |

## Not yet placed

None.

## Changes to this plan

Older entries are in the git history of this file.

- 2026-12-14, INTAKE of investigate-google-calendar: in progress; B-220 (agent-friendly logging) added at the user's request and left under Not yet placed (1 item, no grooming due).
- 2026-12-14, BUILD of investigate-google-calendar: row 81 and B-166 re-estimated ($18-35, 70-130 min, from $12-25, 40-80 min) for the setup spike and the Google secret shapes; row 81's kind set to team (most of its work is records and the spike); B-215 re-estimated on the spike's facts ($35-75, 120-240 min, from $40-90); B-221, B-222 and B-223 added from ADR-47's Deferred table and left under Not yet placed (4 items: a grooming is due at CLOSE).
- 2026-12-14, CLOSE of investigate-google-calendar: done (e73ec0f), wave 28 moved to Done; connect-google-calendar next; 4 items wait unplaced, so a grooming is due.
- 2026-12-14, INTAKE of add-agent-logging: in progress; connect-google-calendar next after it.
- 2026-12-14, VERIFY of add-agent-logging: B-227 added from the expert's demo findings F-03 to F-05, left under Not yet placed (2 items, no grooming due).
- 2026-12-14, PROPOSE of add-agent-logging: row 82 re-estimated (large, $19-26, 25-40 min, from medium, $12-20, 45-75 min) for its 20 scenarios and ADR-48; B-226 added from the expert's spec findings and left under Not yet placed (1 item, no grooming due).
- 2026-12-14, grooming (approved, answers 1a, 2a, 3a): add-agent-logging (B-220) placed first, narrowed to an opt-in trace file, before the calendar work so its network failures are traced; B-215 split into connect-google-calendar and sync-google-calendar (B-224), since its estimate ran past the largest change; B-221, B-222, B-223 and the new B-225 parked.
- 2026-12-14, CLOSE of add-agent-logging: done (332e788); B-228, B-229 and B-230 added at G2 and CLOSE, left under Not yet placed (5 items: a grooming is due); connect-google-calendar next.
- 2026-12-14, grooming after add-agent-logging (approved): B-230 into connect-google-calendar; B-231 split from B-226 and B-227 and planned with B-229 as add-trace-timing before sync, so the first sync failures are traced (subject-matter expert's consult); B-228 into tighten-spec-coverage; B-226 and B-227 parked; B-215 and B-224 gain a line on calendar error text in the trace.
- 2026-12-14, INTAKE of connect-google-calendar: in progress; add-trace-timing next after it.
- 2026-12-14, PROPOSE of connect-google-calendar: row 83 re-estimated as large, $16-38, 30-85 min (from medium, $16-37, 62-125 min), for the listener and the client file the interview added (ADR-49) and the scenarios the spec reviews added.
- 2026-12-14, CLOSE of connect-google-calendar: done (db84186), wave 30 moved to Done; B-235 and B-236 added at VERIFY and G2, left under Not yet placed (5 items: a grooming is due); add-trace-timing next.
- 2026-12-14, grooming after connect-google-calendar (approved): B-236 placed before sync as refine-calendar-connect (the user's G2 answer); B-234 a light-lane row before sync so its QA can test the sign-in; B-233 into sync-google-calendar, which sync's new subcommand needs; B-235 right after sync (the expert: it matters once tasks depend on the sign-in, which ends weekly in Testing); B-232 parked, since listing calendars needs a scope wider than calendar.app.created (the expert's consult); B-224 gains the invalid_grant line.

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
| accept-one-digit-date-parts | 2026-12-11 | 8c48984 | B-208 |
| classify-wrapped-calls | 2026-12-11 | e38c195 | B-209 |
| apply-retro-12-proposals | 2026-12-11 | 3824dc2 | B-200, B-201, B-202, B-203, B-204, B-205, B-212 |
| add-security-architect | 2026-12-13 | 297df97 | B-172 |
| refine-due-time-refusal | 2026-12-13 | c8c0ca8 | B-211, B-210 |
| investigate-google-calendar | 2026-12-14 | e73ec0f | B-166 |
| add-agent-logging | 2026-12-14 | 332e788 | B-220 |
| connect-google-calendar | 2026-12-14 | db84186 | B-215, B-230 |
