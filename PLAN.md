# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-02,
at the CLOSE of choose-notification-channel.

## At a glance

- **Next:** speed-up-qa (B-110, B-111), then build-notifier, lessons-into-skills and
  add-devops-engineer; fix-red-collection-errors in the light lane. A grooming is due
  first: 4 items wait under "Not yet placed".
- **To do:** 5 changes, $71-148 and 220-465 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 6 items; the next grooming places each in the plan (the user, 2026-12-02).
- **Watch:** the gate's `pytest --cov` run is about 16-30 s on parallel workers (ADR-26);
  B-98 comes back if it passes 30 s; at choose-notification-channel four runs took 36.0,
  28.9, 28.2 and 31.7 s (median 30.3 s). A full QA pass is about 12.5 minutes; speed-up-qa
  targets about 2.5.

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
B-111). The notification decision comes first because the user rated it important; the QA
speed-up comes before the notifier build because it saves about 25 minutes on every later
change (R-07's time analysis). The product backlog is empty after wave 3; the user adds
product items when they come.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 15 | choose-notification-channel | B-109 | done (2026-12-02, 64e0619) | medium | 7-14 | 20-45 | A `/stack` comparison of channels (ntfy, a Telegram bot, Pushover, email) for phone and desktop notices, an ADR, and the secret's home |
| 16 | speed-up-qa | B-110, B-111 | next | medium | 14-29 | 45-90 | The QA engineer runs no full pack of its own; the real-time scenarios on a fake clock or in a slow set; the scripted pass selects by the delta's capabilities |
| 17 | build-notifier | B-112 | planned | large | 18-34 | 60-125 | Notices on the phone and the desktop at every point the team waits for the user, with a short brief, and a watchdog for failures outside the session |
| 18 | lessons-into-skills | B-107 | planned | large | 26-47 | 75-130 | The 22 lessons that live only outside skills move into skills; ADR-20's record keeps the evidence |
| 19 | add-devops-engineer | B-106 | planned | medium | 10-32 | 30-100 | A devops engineer's agent and skill; an advisory role or its own write lane, settled at PROPOSE |

## Wave 6: light lane

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 20 | fix-red-collection-errors | B-94 | planned | small | 3-6 | 10-20 | The `red` task reports a module that fails at import as red, and takes parametrized ids |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-40 | One description of the repository's structure (the profile's paths and `STRUCTURE.md`) | the next grooming places it (the user, 2026-12-02) |
| B-45 | The team core's tools and formats kept apart from this project's records | the next grooming places it (the user, 2026-12-02) |
| B-73 | ADR-23's level 2: an engine that also starts the agents | the next grooming places it (the user, 2026-12-02) |
| B-84 | The maker guard allows `git ls-files` and `pytest --collect-only` | the next grooming places it (the user, 2026-12-02) |
| B-90 | The code reviewer reads far more than its diff | the next grooming places it (the user, 2026-12-02) |
| B-98 | Area test sets in the `green` task, with a full gate at VERIFY (ADR-26 step 2) | the next grooming places it (the user, 2026-12-02) |

## Not yet placed

- B-113: rename the project folder to `tq` and publish it on GitHub (the user, 2026-12-02)
- B-114: the team's stats and analytics as executable Jupyter notebooks (the user, 2026-12-02)
- B-115: answer the team from the phone, replies to a notice reach the Lead (the user, 2026-12-02, at choose-notification-channel's interview)
- B-116: switch the phone notices to Pushover if Telegram proves unreliable (the user, 2026-12-02, at choose-notification-channel's G2)

## Changes to this plan

The latest first. Earlier entries, from 2026-11-27 on, are in the versions of this file at
commits d68597a and 76bd701 (`git show 76bd701:PLAN.md`).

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
