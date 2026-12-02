# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-02,
at the CLOSE of speed-up-qa.

## At a glance

- **Next:** build-notifier (B-112), then lessons-into-skills and add-devops-engineer;
  fix-red-and-guard-commands in the light lane; then the team's records and reach (wave 7)
  and the Lead's and the gate's speed (wave 8).
- **To do:** 9 changes, $140-277 and 390-815 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 2 items (B-115, B-116), both until build-notifier's notices have been used.
- **Watch:** the gate's `pytest --cov` run is about 16-30 s on parallel workers (ADR-26);
  at choose-notification-channel four runs took 36.0, 28.9, 28.2 and 31.7 s (median
  30.3 s); split-test-sets (B-98, wave 8) answers it. Since speed-up-qa the QA pack
  (`qa-end`, `fixes`) takes 178-189 s against 12.5 minutes for a full pass before; QS-11
  aims at 150 s, and B-118 (the storage scenarios' real 6-second lock waits) is the item
  that would close the gap. notebook-analytics (B-114) comes before retro R-08.

## How the plan is kept

- The waves are worked in order, and so are the rows inside a wave. A row is one OpenSpec
  change, and its items are backlog IDs whose triggers name that change.
- Status: `next`, `planned`, `in progress (<date>)` or `done (<date>, <archive commit>)`.
- Every row not done carries an estimate (L-39) of size, cost and time. Cost and time are
  ranges for G1 to G2, made as `.claude/skills/effort-estimation/SKILL.md` says. Actuals
  are in `docs/team/estimates.md`.
- At CLOSE, the Lead marks the change done, sets the next row `next`, and places each new
  backlog item in its row or under "Not yet placed". A grooming rewrites the plan after the
  user approves its brief (`change-lifecycle`, section 7).
- Every open backlog item appears exactly once: in a row, under "Parked" or under "Not yet
  placed". A low-priority item is parked, never dropped (L-49). `tests/unit/test_plan.py`
  checks this and the columns.
- The plan stays readable at a glance (L-48): the summary above, and only the latest
  changes to the plan below.

## Wave 5: the user's notices, QA's wall time, the team's skills and roles

Team tooling the user asked for (B-109, B-107, B-106) and the retro's QA findings (B-110,
B-111). The QA speed-up comes before the notifier build because it saves about 25 minutes
on every later change (R-07's time analysis). B-90 joins add-devops-engineer: both edit
agent files under one prompt audit. The product backlog is empty after wave 3; the user
adds product items when they come.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 15 | choose-notification-channel | B-109 | done (2026-12-02, 64e0619) | medium | 7-14 | 20-45 | A `/stack` comparison of channels for phone and desktop notices, ADR-27 (a Telegram bot, healthchecks.io, an owner-only secret file) |
| 16 | speed-up-qa | B-110, B-111 | done (2026-12-02, d36eb07) | large | 20-38 | 70-140 | The QA engineer runs no full pack of its own; five real-time scenarios on a fake clock in the runner, QA-127 and QA-153 in a slow set on the real clock (ADR-28); every new file and capability mapped; toast lines and digits in expected output (B-101's extras, the user at PROPOSE) |
| 17 | build-notifier | B-112 | next | large | 18-34 | 60-125 | Notices on the phone (Telegram) and the desktop at every point the team waits for the user, with a short brief, and a healthchecks.io watchdog for failures outside the session (ADR-27) |
| 18 | lessons-into-skills | B-107 | planned | large | 26-47 | 75-130 | The 22 lessons that live only outside skills move into skills; ADR-20's record keeps the evidence |
| 19 | add-devops-engineer | B-106, B-90 | planned | medium | 13-38 | 45-130 | A devops engineer's agent and skill (an advisory role or its own write lane, settled at PROPOSE), and a code reviewer that reads its diff first and little else |

## Wave 6: light lane

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 20 | fix-red-and-guard-commands | B-94, B-84 | planned | small | 6-13 | 20-45 | The `red` task reports a module that fails at import as red and takes parametrized ids; the maker guard allows `git ls-files` and `pytest --collect-only` |

## Wave 7: the team's records and reach

The user's two requests of 2026-12-02 (B-114, B-113) and the core's separation they bear
on. The notebooks come first because B-114 must land before retro R-08; the repository is
published after the team core is separated from this project's records, so the published
tree shows the split (the user approved the order at this grooming).

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 21 | notebook-analytics | B-114 | planned | large | 25-45 | 60-120 | The team's cost, work, estimate and time reports as executable Jupyter notebooks, the R-07 time analysis rebuilt as one; a decision first on dependencies and the gates |
| 22 | separate-team-core | B-45 | planned | medium | 18-34 | 40-80 | The team core's tools and formats apart from this project's records, and one description of the repository's structure (B-40 merged in) |
| 23 | publish-on-github | B-113 | planned | medium | 8-18 | 30-60 | A pre-publication check, the repository on GitHub (each outward step on the user's go-ahead), and the folder renamed to `tq` with the session folder moved |

## Wave 8: the Lead's and the gate's speed

The previously parked items the user asked to place (B-73, B-98): the Lead's share stayed
about 67% at R-07, and the gate's pytest run reached a 30.3 s median.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 24 | decide-engine-level-2 | B-73 | planned | medium | 8-16 | 20-45 | A spike and a decision on ADR-23's level 2: an engine that also starts the agents |
| 25 | split-test-sets | B-98 | planned | large | 18-32 | 40-80 | Area test sets in the `green` task with a full gate at VERIFY (ADR-26 step 2) |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-115 | Answer the team from the phone: replies to a notice reach the Lead | the first retro after build-notifier is archived, or the user's request |
| B-116 | Switch the phone notices to Pushover if Telegram proves unreliable | build-notifier's spike or a week of use shows late, silent or held-back Telegram notices, or the first retro after build-notifier |

## Not yet placed

- B-117 KPIs for the project's development, grounded on quality attribute scenarios (the
  user at speed-up-qa's G1; medium, $8-18, 30-60 min; likely with notebook-analytics, B-114).
- B-118 Shorten the busy-database scenarios' real lock waits (speed-up-qa's VERIFY; small,
  $3-8, 15-30 min; the light lane or with B-117's measures).
- B-119 Fix the findings of the whole-spec review of 2026-12-02 (1 major, 7 minor; medium,
  $14-28, 45-90 min; a change of its own, product contract work).

## Changes to this plan

The latest first. Earlier entries, from 2026-11-27 on, are in the versions of this file at
commits d68597a and 76bd701 (`git show 76bd701:PLAN.md`).

- 2026-12-02, CLOSE of speed-up-qa: done (d36eb07; $26.80 against $20-38, 63 min against
  70-140); build-notifier next; B-117 (the user's G1 answer) and B-118 (the Lead's VERIFY
  measurement) wait under "Not yet placed", 2 items, so no grooming is due.

- 2026-12-02, grooming after choose-notification-channel, approved by the user: nothing
  dropped; B-40 merged into B-45 (separate-team-core); every item parked at the grooming
  after R-07 placed, as the user asked then: B-90 into add-devops-engineer, B-84 with B-94
  in the light lane (fix-red-and-guard-commands, renamed from fix-red-collection-errors),
  B-45 and B-113 in wave 7 after B-114's notebooks, B-73 and B-98 in wave 8; B-115 and
  B-116 parked until build-notifier's notices have been used (the user's G2 note).
- 2026-12-02, CLOSE of choose-notification-channel: done with 64e0619 (ADR-27: a
  Telegram bot, healthchecks.io, an owner-only secret file); speed-up-qa next; B-112's
  estimate raised from $16-30, 50-110 min to $18-34, 60-125 min for ADR-27's added work;
  B-115 (replies from the phone, the user at the interview) and B-116 (the Pushover
  fallback, which the user put in the backlog at G2 until Telegram is built and used) wait
  under "Not yet placed", which now holds 4 items, so a grooming is due before speed-up-qa.

- 2026-12-02, grooming after R-07, approved by the user: B-101 merged into B-110; B-109
  split into a decision (choose-notification-channel) and a build (B-112, build-notifier);
  wave 5 in the brief's order; B-94 to the light lane; B-73 re-parked (L-54 targets the
  Lead's waits first); the user asked that the next grooming place every parked item in the
  plan; done wave 3's rows are in Done below.
- 2026-12-02, CLOSE of split-due-expressions: done with 5be8f01; the plan has no planned
  change left, so retro R-07 and the grooming come next (roster, L-53).
- 2026-12-02, CLOSE of polish-task-id-form: done with f93b586; split-due-expressions
  next; B-109 (the user's: notifications, important) waits under "Not yet placed" with
  B-106 and B-107; the grooming they make due is held until after R-07 (roster, L-53).
- 2026-12-02, CLOSE of check-hook-startup: done with 4221ef1 (no code: the installed
  hook is under 45 ms in every round); polish-task-id-form next; it re-measures the hook
  if it adds an import on the path (RK-01, now medium).
- 2026-12-02, CLOSE of close-spec-gaps: done with 3415732; check-hook-startup next;
  B-108 (from its reviews) placed in polish-task-id-form, whose estimate rises from $8-16,
  25-50 min; B-106 and B-107 (the user's, 2026-12-01) wait for the grooming after R-07
  (L-53).
- 2026-12-01, grooming after reschedule-and-duplicate, approved by the user: nothing
  dropped or merged; B-103 placed as check-hook-startup and B-105 with B-104 as
  polish-task-id-form; close-spec-gaps stays next, ahead of both, because its items are
  long outstanding (the user's choice); parked items unchanged.
- 2026-12-01, CLOSE of reschedule-and-duplicate: done with f5a7eb3; close-spec-gaps
  next; B-104 and B-105 wait under "Not yet placed", which now holds 3 items, so a
  grooming is due.
- 2026-12-01, CLOSE of polish-cli-wording: done with dd2d857; reschedule-and-duplicate
  next; B-102 placed in close-spec-gaps (estimate raised from $10-20, 20-45 min);
  B-103 waits for the next grooming.
- 2026-11-30, grooming after retro R-06, approved by the user:
  - nothing dropped or merged; the whole-spec review of 2026-11-30 deferred its 13
    findings into B-86, B-61 (polish-cli-wording), B-69 (close-spec-gaps) and B-01
    (split-due-expressions), whose estimates rose; B-01 now also splits out the data
    location (F-04);
  - B-95, the user's feature, placed right after polish-cli-wording as
    reschedule-and-duplicate, ahead of the spec gaps (features first);
  - B-73, B-84, B-90, B-94 and B-101 re-parked with new comeback conditions from the R-06
    figures (B-73's and B-84's triggers had fired; their fixes would save little);
  - the done waves 2 and 4 left the plan; their rows are in Done below.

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
