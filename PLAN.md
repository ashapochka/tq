# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-02,
at the CLOSE of split-due-expressions.

## At a glance

- **Next:** retro R-07 and the grooming; choose-notification-channel (B-109) is next provisionally.
- **To do:** 1 provisional change, $6-12 and 20-40 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 8 items, each with when it comes back.
- **Watch:** the gate's `pytest --cov` run is about 14-26 s on parallel workers (ADR-26);
  B-98 comes back if it passes 30 s. The QA scripted pass is about 9 minutes; B-101 comes
  back if it passes 12.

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

## Wave 3: wording, the reschedule feature, spec gaps, the task-ID form

Product work. The feature came right after the wording change, whose split of
`cli/parsers.py` (B-93) it needed. The long-outstanding spec gaps come next (the user's
order at the grooming of 2026-12-01), then the hook's start-up and the task-ID form.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 5 | polish-cli-wording | B-93, B-61, B-63, B-86, B-99 | done (2026-12-01, dd2d857) | large | 30-52 | 60-120 | `render.py` and `cli/parsers.py` split by job first (RK-12); then the wording polish, the prompts on standard error and their Ctrl-D and Ctrl-C, five small code points, and `tq --help`, `--help` on every command, an unknown command and a bare `tq when` specified |
| 12 | reschedule-and-duplicate | B-95 | done (2026-12-01, f5a7eb3) | large | 25-45 | 60-110 | `tq <id>` shows tasks, `tq <id>... --due <value>` changes their due time (or removes it with `none`), and `tq dup <id> [--due <value>]` adds a copy |
| 6 | close-spec-gaps | B-69, B-102 | done (2026-12-02, 3415732) | medium | 12-24 | 25-55 | The views' tie order, rules stated twice, error-message checks, and the gaps of the whole-spec review of 2026-11-30 (purge's Purpose, abbreviated options, `done`'s usage errors, the version file); the piped empty title answer and the priority refusal's quotes |
| 13 | check-hook-startup | B-103 | done (2026-12-02, 4221ef1) | small | 3-8 | 10-25 | The installed `tq watch --once` measured as ADR-14's spike did; above 45 ms median, `cli.capture` imported only when needed, otherwise RK-01's trigger settled |
| 14 | polish-task-id-form | B-105, B-104, B-108 | done (2026-12-02, f93b586) | medium | 11-24 | 35-75 | `tq 3 done` hints `tq done 3`; `tq 3` and purge's listing read without the write lock, as `tq list` does; the parser's own error lines escape control characters and quote like `tq`'s messages |
| 7 | split-due-expressions | B-01 | done (2026-12-02, 5be8f01) | large | 28-50 | 30-80 | The due-expression grammar and the data location each become their own capability; the wording settled; the time-zone scenario moved; the autumn daylight-saving overlap decided |

## Wave 5: provisional, until the grooming after R-07

Set at the CLOSE of split-due-expressions so that the plan keeps a next change while the
grooming brief waits for the user: B-109 is the item the user rated important, and the
backlog research of 2026-12-02 suggests deciding its channel first. The grooming confirms
or reorders it.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 15 | choose-notification-channel | B-109 | next | medium | 6-12 | 20-40 | A `/stack` comparison of channels (ntfy, a Telegram bot, Pushover, email) for phone and desktop notices, an ADR, and the secret's home; the build follows as its own change |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-40 | One description of the repository's structure (the profile's paths and `STRUCTURE.md`) | a change has to edit both for the same path |
| B-45 | The team core's tools and formats kept apart from this project's records | the team core is first copied to another project, or packaged as a plugin |
| B-73 | ADR-23's level 2: an engine that also starts the agents | retro R-07, if the Lead's share of the cost is still above 65% |
| B-84 | The maker guard allows `git ls-files` and `pytest --collect-only` | a change's test-engineer runs average more than two denied calls each |
| B-90 | The code reviewer reads far more than its diff | a change's code reviews average above $1.20 a run |
| B-94 | The workflow `red` task takes parametrized test ids and reports a collection error as red | a red run needs a parametrized id with spaces, or meets a module that fails at import |
| B-98 | Area test sets in the `green` task, with a full gate at VERIFY (ADR-26 step 2) | the gate's pytest line is above 30 s as the median of 3 runs, or a time box overruns on the gate |
| B-101 | QA moves the installed `tq`'s clock; `XDG_DATA_HOME` values | the QA scripted pass takes more than 12 minutes, or a QA run reports the data-home cases uncovered again |

## Not yet placed

- B-106: a devops engineer on the team, its agent definition and skill (the user, 2026-12-01)
- B-107: turn the lessons record into skills (the user, 2026-12-01)
- B-110: cut QA's wall time (retro R-07)
- B-111: the scripted QA pass selects too much (retro R-07)

## Changes to this plan

The latest first. Earlier entries, from 2026-11-27 on, are in the versions of this file at
commits d68597a and 76bd701 (`git show 76bd701:PLAN.md`).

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
