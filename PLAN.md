# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-11-30,
at the close of improve-qa-runner.

## At a glance

- **Next:** the retro (R-06) and the whole-spec review, both due at 8 archives, then the
  grooming, whose plan the user approves. Then polish-cli-wording (B-93, B-61, B-63, B-86,
  B-99), the rest of wave 3. Wave 4 is done: the user asked for it in one unattended run
  (L-51).
- **To do:** 3 changes, $57-107 and 75-185 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 7 items, each with when it comes back.
- **Watch:** the gate's `pytest --cov` run is about 14-26 s on parallel workers (ADR-26),
  3496 tests; B-98 comes back if it passes 30 s. The QA scripted pass is about 9 minutes
  (B-101's real-clock waits).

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

## Wave 2: light lane

Small tooling fixes: a failing test, the gates, one code review and a commit
(`change-lifecycle`, Light lane).

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 3 | delete-real-data-guard | B-91 | done (2026-11-30, 9df6c09) | medium | 6-12 | 20-40 | The real-data guard that no hook runs is deleted, with its tests (about 1,200 lines) |

## Wave 3: spec gaps and defects

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 4 | settle-database-failures | B-68, B-71, B-85 | done (2026-11-30, a0ff641) | medium | 20-38 | 40-80 | A damaged, newer or blocked database gets its scenario and advice and names its file (fixes D-11); whether a reader waits for a write lock is decided; the data location and its `/mnt` refusal completed |
| 5 | polish-cli-wording | B-93, B-61, B-63, B-86, B-99 | next | large | 24-46 | 35-75 | `render.py` and `cli/parsers.py` split by job first (RK-12); then the wording polish, the prompts on standard error, five small code points, and `tq --help`, an unknown command and a bare `tq when` specified |
| 6 | close-spec-gaps | B-69 | planned | medium | 8-16 | 15-40 | The views' tie order, rules stated twice and error-message checks from the review of 2026-11-28 |
| 7 | split-due-expressions | B-01 | planned | large | 25-45 | 25-70 | The due-expression grammar becomes its own capability; the wording settled; the time-zone scenario moved; the autumn daylight-saving overlap decided |

## Wave 4: testing improvements

The user asked on 2026-11-30 for this whole wave in one unattended run (L-51), ahead of
the rest of wave 3.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 8 | speed-up-test-suite | B-78, B-79, B-80, B-81 | done (2026-11-30, 1b93b3f) | large | 26-46 | 40-90 | Parallel test workers in a full gate (ADR-26; area sets parked as B-98), shorter real waits, scripts tested in-process |
| 9 | slim-test-layers | B-75, B-82, B-83 | done (2026-11-30, 5b4a18d) | large | 18-32 | 25-60 | Each check at the lowest layer that can make it, the duplicated end-to-end tests cut, the guard tables trimmed, the weak tests made able to fail |
| 10 | tidy-test-support | B-77, B-48, B-96, B-100 | done (2026-11-30, 441ca93) | medium | 16-32 | 40-95 | One shared CLI runner, git helper, QA fakes and hook payloads; layer tests that check the allowed edges |
| 11 | improve-qa-runner | B-92 | done (2026-11-30, 20d1b1f) | large | 18-32 | 45-90 | The QA runner gives a command a pseudo-terminal, makes a database of N tasks and writes IDs of N digits |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-40 | One description of the repository's structure (the profile's paths and `STRUCTURE.md`) | a change has to edit both for the same path |
| B-45 | The team core's tools and formats kept apart from this project's records | the team core is first copied to another project, or packaged as a plugin |
| B-73 | ADR-23's level 2: an engine that also starts the agents | retro R-06, if BUILD is still above four Lead calls per task group |
| B-84 | The maker guard allows `git ls-files` and `pytest --collect-only` | a change's test-engineer runs average more than one denied call each |
| B-90 | The code reviewer reads far more than its diff | retro R-06, with the run figures (its 1 USD trigger fired at reopen-and-purge) |
| B-101 | QA moves the installed `tq`'s clock; `XDG_DATA_HOME` values | a QA run needs a real-clock wait over 60 s, or reports the data-home cases uncovered again, or the grooming after R-06 |
| B-98 | Area test sets in the `green` task, with a full gate at VERIFY (ADR-26 step 2) | the gate's pytest line is above 30 s as the median of 3 runs, or a time box overruns on the gate |

## Not yet placed

- B-94: the workflow `red` task takes parametrized test ids and reports a collection error as red (small, $4-8, 10-25 min; added at add-task-notifications)
- B-95: reschedule a task with `tq <id> --due`, and duplicate one with `tq dup <id> --due` (large, $25-45, 50-100 min; the user's request, 2026-11-30)

## Changes to this plan

The latest first. Earlier entries, from 2026-11-27 on, are in the version of this file at
commit d68597a (`git show d68597a:PLAN.md`).

- 2026-11-30, CLOSE of improve-qa-runner (20d1b1f), accepted by the Lead under L-51:
  - B-92 done; $23.08 and 195 minutes against $18-32 and 45-90 (a QA run of about 109
    minutes; the user's correction L-52); B-101 parked (the clock, `XDG_DATA_HOME` values);
    B-99 and B-101 gained QA R-30 observations;
  - wave 4 is done; the retro and the whole-spec review are due, then the grooming;
    polish-cli-wording is next.
- 2026-11-30, CLOSE of tidy-test-support (441ca93), accepted by the Lead under L-51:
  - B-77, B-48, B-96 and B-100 done; $13.42 and 57 minutes against $16-32 and 40-95;
  - B-100 was a test that inherited an ignored SIGINT, not a product defect; B-99 gained a
    QA observation (no estimate change);
  - improve-qa-runner is next.
- 2026-11-30, CLOSE of slim-test-layers (5b4a18d), accepted by the Lead under L-51:
  - B-75, B-82 and B-83 done; $12.16 and 62 minutes against $18-32 and 25-60; 3703 to 3435
    tests;
  - B-99 (three QA observations) went to polish-cli-wording, raising it by $2-4 and 5-10
    minutes; B-100 (a `watch` Ctrl-C timeout seen once) went to tidy-test-support, raising
    it by $3-6 and 10-25 minutes; B-92 gained QA-153's real-clock wait;
  - tidy-test-support is next.
- 2026-11-30, CLOSE of speed-up-test-suite (1b93b3f), accepted by the Lead under L-51:
  - B-78 to B-81 done, and B-97 (QA verified D-13); $13.31 and 46 minutes against $26-46
    and 40-90; the gate's pytest went from 66.7 s to about 15 s (ADR-26);
  - B-98 (the area test sets, ADR-26 step 2) is new and parked until the gate passes 30 s;
  - the user asked for the whole of wave 4 in one run, so slim-test-layers is next, ahead
    of polish-cli-wording, whose row lost B-97 ($1-2 and 2-5 minutes less).
- 2026-11-30, CLOSE of settle-database-failures (a0ff641):
  - B-68, B-71 and B-85 done, with D-11; $17.17 and 115 minutes against $20-38 and 40-80;
  - D-13, found and fixed in the change, waits for QA's verification: B-97, placed in
    polish-cli-wording (the next change that runs QA, at the latest), whose estimate rose
    by $1-2 and 2-5 minutes;
  - B-96 (the `/mnt` tests' location) went to tidy-test-support and B-92 grew, both with
    revised estimates;
  - the gate's test run reached 60 s, so speed-up-test-suite is next, ahead of
    polish-cli-wording.
- 2026-11-30, close of delete-real-data-guard (light lane, 9df6c09):
  - B-91 done; QA-017's date-dependent padding went to B-92 (no estimate change);
  - the test gate stayed under 60 s, so the waves keep their order; settle-database-failures
    is next.
- 2026-11-30, CLOSE of add-task-notifications:
  - wave 1 was built as one change (L-50), $26.41 and 78 minutes against $30-52 and
    60-120; the user accepted ADR-14, RK-13 to RK-16 and RK-01's change;
  - the unsearchable data folder went to B-68 and the fake `powershell.exe` with the 60 s
    cap to B-92, both with revised estimates; B-94 is new;
  - delete-real-data-guard is next.
- 2026-11-29, grooming after reopen-and-purge, approved by the user:
  - nothing dropped or merged: the user had the brief park the six items it proposed to
    drop (L-49), and B-48 and B-92 went to wave 4 as testing improvements;
  - the user reordered the waves: features first, then the light lane, then spec gaps and
    defects, then testing improvements, a new wave that holds every testing item not in
    another wave;
  - B-93 (split `render.py` and `cli/parsers.py`, RK-12) heads polish-cli-wording;
  - tidy-structure-and-tests is gone: B-77 and B-48 are now tidy-test-support, and B-40 is
    parked;
  - applied the process changes the user approved at the CLOSE of
    fix-red-ids-and-qa-commands: rituals every 8 archives, the light lane in the lifecycle,
    and this one-page layout (L-48).
- 2026-11-29, CLOSE of reopen-and-purge:
  - the user accepted ADR-24 (purge, superseding ADR-07) and ADR-25 (a command's own texts
    may live in its `cli` module), with RK-12;
  - the prompts-on-stderr question went to B-61;
  - B-92 was new, and B-61 and B-78 were extended (B-78 with the user's per-area test
    sets);
  - the user asked for this grooming.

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
