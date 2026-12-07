# Work plan

The order in which the team works through the backlog. `BACKLOG.md` holds each item's
detail (why, trigger, estimate); this page says what comes next. Last updated: 2026-12-07,
after the whole-spec review of that day.

## At a glance

- **In progress:** none. **Next:** close-spec-review-findings-3 (wave 11).
- **To do:** 8 changes, $57-120 and 220-455 minutes from G1 to G2, PROPOSE not included.
- **Open defects:** none.
- **Parked:** 7 items (B-115, B-116, B-120, B-129, B-132, B-134, B-142), each until its own condition (see Parked).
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
- At CLOSE, the Lead marks the change done, sets the next row `next`, and places each new
  backlog item in its row or under "Not yet placed". A grooming rewrites the plan after the
  user approves its brief (`change-lifecycle`, section 7).
- Every open backlog item appears exactly once: in a row, under "Parked" or under "Not yet
  placed". A low-priority item is parked, never dropped (L-49). `tests/records/unit/test_plan.py`
  checks this and the columns.
- The plan stays readable at a glance (L-48): the summary above, and only the latest
  changes to the plan below.

## Wave 5: the user's notices, QA's wall time, the team's skills and roles

Team tooling the user asked for (B-109, B-107, B-106) and the retro's QA findings (B-110,
B-111). The whole-spec review of 2026-12-02 (B-119) goes first among the open rows: the
product comes first (L-46), and its F-01 is a major gap in the contract. The QA speed-up comes before the notifier build because it saves about 25 minutes
on every later change (R-07's time analysis). B-90 joins add-devops-engineer: both edit
agent files under one prompt audit. The product backlog is empty after wave 3; the user
adds product items when they come.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 15 | choose-notification-channel | B-109 | done (2026-12-02, 64e0619) | medium | 7-14 | 20-45 | A `/stack` comparison of channels for phone and desktop notices, ADR-27 (a Telegram bot, healthchecks.io, an owner-only secret file) |
| 16 | speed-up-qa | B-110, B-111 | done (2026-12-02, d36eb07) | large | 20-38 | 70-140 | The QA engineer runs no full pack of its own; five real-time scenarios on a fake clock in the runner, QA-127 and QA-153 in a slow set on the real clock (ADR-28); every new file and capability mapped; toast lines and digits in expected output (B-101's extras, the user at PROPOSE) |
| 17 | close-spec-review-findings | B-119 | done (2026-12-02, bca907c) | medium | 14-28 | 45-90 | The 8 findings of the whole-spec review of 2026-12-02: a past date without a time of day specified, several unknown IDs and their order of refusals, exact exit statuses, rules moved to the one spec that owns them, and task-show's Purpose; spec text, scenarios and tests (the code already behaves so) |
| 18 | build-notifier | B-112 | done (2026-12-02, 1d1c5b5) | large | 22-40 | 70-140 | Notices on the phone (Telegram) and the desktop at every point the team waits for the user, with a short brief, a `Notification` hook for permission and idle waits, and a healthchecks.io watchdog that pings only while the team works (ADR-27, ADR-29) |
| 19 | lessons-into-skills | B-107 | done (2026-12-02, bbd6615) | large | 22-42 | 60-120 | 14 of the 23 lessons that live outside skills move into core skills (a new `team-retro` skill among them); the other 9 state why they stay (the user's authority, enforced, always on); ADR-30 amends ADR-20; the record keeps the evidence |
| 20 | add-devops-engineer | B-106, B-90 | done (2026-12-02, 5914d7e) | large | 28-48 | 80-150 | A devops engineer: a third maker on sonnet / medium in its own lane (`scripts/` except the guards, `pyproject.toml`, `uv.lock`; the user at PROPOSE), its skill, on call for environment trouble; and a code reviewer that reads its diff first and little else |

## Wave 6: light lane

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 21 | fix-red-and-guard-commands | B-94, B-84 | done (2026-12-02, 25a544e) | small | 6-13 | 20-45 | The `red` task reports a module that fails at import as red and takes parametrized ids; the maker guard allows `git ls-files` and `pytest --collect-only`. Lanes since ADR-31: the `red` task (`flow_red.py`, a check script) is the devops engineer's, its first ops run; the guard is the Lead's |
| 22 | shorten-lock-waits | B-118 | done (2026-12-03, c6a02af) | small | 3-8 | 15-30 | The storage and task-ID scenarios' real 6-second lock waits shortened or merged, so the QA pack nears QS-11's 150 s |

## Wave 7: the Lead's and the gate's speed

Worked first (the user, at the grooming after retro R-08): the Lead was 70% of the cost
at R-08 and the user set its share target to 50%, so the drafting agent comes first (B-128,
L-61); the gate's median reached about 39 s. The decision on ADR-23's level 2 follows it,
then the two light-lane fixes (B-122, B-127) and the test sets. The grooming of 2026-12-04
put the spec review's findings first (the product comes first, L-46). The grooming after
move-tests-into-areas put two light-lane fixes before split-test-sets: B-136's test fails at random in the gate split-test-sets runs often, and B-135's trigger would fire again on its pytest-config edits.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 30 | delegate-lead-drafting | B-128 | done (2026-12-04, af925a7) | large | 20-38 | 45-100 | A drafter on sonnet, a fourth maker fenced to the change folders and the planning records (ADR-34), for the Lead's reading, PROPOSE drafts, acceptance-report sections and CLOSE bookkeeping, and the retro's transcript measures as a script (L-61; the Lead's share toward 50%) |
| 31 | decide-engine-level-2 | B-73 | done (2026-12-04, 0d59c7a) | medium | 10-20 | 30-60 | A spike (three headless `claude -p --agent` runs and one Claude Code workflow) and a decision on ADR-23's level 2: an engine that also starts the agents, the Lead still confirming red |
| 37 | close-spec-review-findings-2 | B-131 | done (2026-12-04, d7f8de3) | medium | 12-26 | 30-75 | The 12 accepted findings of the whole-spec review of 2026-12-04: failure-reporting's Purpose, `dup` and rescheduling under a closed pipe, `add --due` with no value, the task ID form's odd IDs, the 09:00 edge, the busy-database wait, a testable interrupted add, the reminder instant, the bin-before-done order, schema wording, one term for the due expression, and `midnight`; spec text, scenarios and tests (code only where a probe shows it differs) |
| 32 | show-red-import-error | B-122 | done (2026-12-04, e2197c3) | small | 2-5 | 10-20 | Light lane: the red verdict shows the import error of a module that fails at import |
| 33 | trim-review-diff | B-127 | done (2026-12-04, 22008f8) | small | 3-6 | 15-30 | Light lane: the review diff leaves out the notebooks' outputs, so a code review of a notebook change reads its code, not its charts |
| 38 | warn-unread-transcripts | B-130 | done (2026-12-04, 5af06a9) | small | 3-6 | 15-30 | Light lane: harvest prints a warning per transcript it does not read (a workflow's agents under `subagents/workflows/`, a headless `claude -p --agent` session), with a fixture test each; the devops engineer's lane |
| 39 | move-tests-into-areas | B-123, B-126 | done (2026-12-04, dc47419) | large | 22-40 | 60-120 | Every test in an area folder (`tests/product`, `tooling`, `records`, `shared`, layers below; ADR-26 decision 3), the paths that name them updated, fewer notebook runs in the runner's tests (B-123) and its summary read from stdout only (B-126); every gate run stays full |
| 40 | fix-racy-review-diff-test | B-136 | done (2026-12-04, 6f51d99) | small | 1-3 | 5-15 | Light lane: the review-diff test's edit changes the file's size, so git cannot take the changed notebook for unchanged and the gate stops failing at random |
| 41 | narrow-architecture-trigger | B-135 | done (2026-12-04, 3338d72) | small | 2-5 | 10-20 | Light lane: the structural trigger fires only when pyproject.toml's dependencies, optional dependencies, dependency groups or `requires-python` change (a uv.lock change alone does not: the user, 2026-12-04), so split-test-sets' pytest-config edits do not ask for an architecture review |
| 34 | split-test-sets | B-98 | done (2026-12-05, 7090380) | medium | 18-34 | 50-100 | Area test sets for the makers' gate runs and the `green` task, selected by the changed files, with a full gate at VERIFY and in `fixes`; ADR-26 rule 2 amended (the user at PROPOSE, 2026-12-04); the area rule for tests that read two areas decided first (RK-35) |

## Wave 8: the team's records and reach

The user's two requests of 2026-12-02 (B-114, B-113) and the core's separation they bear
on; its notebooks and KPIs are done. It follows wave 7 on purpose: the team is put in a
better condition before it is made reusable (the user at the grooming after R-08). The
repository is published after the core is separated, so the published tree shows the split.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 23 | notebook-analytics | B-114 | done (2026-12-03, 7303a70) | large | 28-48 | 60-130 | The team's cost, work, estimate and time reports as executable Jupyter notebooks, the R-07 time analysis rebuilt as one; a decision first on dependencies and the gates |
| 24 | add-team-kpis | B-117, B-124 | done (2026-12-03, 618092a) | large | 18-34 | 45-95 | A short set of KPIs for the team's work (turnaround, cost per change, escaped defects, QA pass time), grounded on the quality attribute scenarios and reported at R-08, in the notebooks; and the retro's review of the cost and time outliers the charts show, each retro placing one or two fixes (B-124, the user at notebook-analytics' G2) |
| 35 | separate-team-core | B-121, B-133, B-138 | done (2026-12-05, 51cd43e) | large | 24-44 | 60-120 | The reusable team core as a quality driver (QS-15, B-121), `STRUCTURE.md` as the one map that carries the named keys the agents read, with one reader and the profile's Paths gone (B-138, ADR-37), and the spec-review report names with a suffix no change name can end in (B-133) |
| 42 | move-team-records | B-45 | done (2026-12-05, 33a24d2) | large | 20-38 | 50-110 | The run records to `records/team/`, both folders read from the map's keys (the user's choice at G2); a `team core` key and QS-15's check over the core files with the stricter literal-path rule; ADR-38 on what a copy carries |
| 43 | move-team-scripts | B-139 | done (2026-12-07, 080cfce) | large | 34-60 | 90-180 | The clean-core scripts and their tests to `scripts/team/` and `tests/team/` (both `team core`), a second import root with one bootstrap, the core cut from the adapter (defect parser, command kinds from the profile, locations from map keys), and QS-15's checks over the code (ADR-39); carries B-139's three points from move-team-records |
| 36 | publish-on-github | B-113 | done (2026-12-07, 24e7191) | medium | 10-20 | 40-90 | A pre-publication check, the repository on GitHub (each outward step on the user's go-ahead), and the folder renamed to `tq` with the session folder moved |

## Wave 9: light lane

Three small tooling fixes, each in the light lane (`change-lifecycle`): B-140's and B-137's triggers fired during move-team-scripts, and B-141 must be done before retro R-10. They follow publish-on-github, which the user asked for first.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 44 | keep-tests-off-real-records | B-140 | done (2026-12-07, fc5d6ae) | small | 3-6 | 20-40 | A guard that fails a test which changes a file under the run records, so no test writes the real records again |
| 45 | fix-kernel-test-timeouts | B-137 | done (2026-12-07, b458765) | small | 3-7 | 15-30 | The notebook-kernel tests no longer time out under the full gate's load; the kernel tests' time rechecked |
| 46 | print-retro-figures | B-141 | done (2026-12-07, ccb5a56) | small | 4-9 | 25-50 | `suite_times.py tests` prints the sums by layer and the kernel tests' sum, and `measures` the Lead's calls and cost per phase per change |

## Wave 10: the team's skills

B-143 is the only item whose trigger names a grooming; the backlog holds no product work (the user named none at this grooming).

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 47 | research-team-skills | B-143 | done (2026-12-07, 7bc0630) | medium | 10-20 | 45-90 | A sourced survey of skills that build, review and improve skills and of skills for the team's tasks, compared with the project's skills, commands and agents, ending in a proposal of which to add or change |

## Wave 11: the specs' review findings

The user placed it first after the whole-spec review of 2026-12-07 (product before harness, L-46).

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 55 | close-spec-review-findings-3 | B-154 | next | medium | 12-26 | 30-75 | The ten findings of the whole-spec review of 2026-12-07 closed: two contradictions settled, one rule made decidable, the missing scenarios added, one term made consistent |

## Wave 12: the team's skills, from the research

The user set this order at research-team-skills' G2: the two new skills first, then the research's seven proposals in rank order, then the debugging research.

| # | Change | Items | Status | Size | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|
| 48 | add-skill-authoring-skill | B-144 | planned | medium | 8-16 | 30-60 | A skill for writing skills, agents and commands to the standard, evals first |
| 49 | add-team-adoption-skill | B-145 | planned | medium | 8-16 | 30-60 | A skill that walks a new project through adopting the team core |
| 50 | split-change-lifecycle | B-146, B-149 | planned | medium | 13-28 | 55-110 | change-lifecycle's core flow under 500 lines, the rarer phases in reference files, with a trial eval of old against new |
| 51 | check-skill-standard | B-147 | planned | small | 3-6 | 15-30 | The skill test checks the standard's size and description limits; mutation-spot-check's description says when |
| 52 | calibrate-estimates | B-148 | planned | small | 4-8 | 20-40 | The retro counts estimate misses and corrects the ranges' bias |
| 53 | tune-team-skills | B-150, B-151, B-152 | planned | small | 5-12 | 25-50 | Three small skill edits: no replacing internals in tests, skill costs at the retro, SFDPOT in QA |
| 54 | research-debugging-skill | B-153 | planned | small | 4-8 | 15-30 | A sourced look at debugging skills, ending in a proposal |

## Parked

| Item | What it is | Comes back when |
|---|---|---|
| B-115 | Answer the team from the phone: replies to a notice reach the Lead | the user asks |
| B-116 | Switch the phone notices to Pushover if Telegram proves unreliable | a Telegram notice is seen late, silent or held back (the user at the grooming after R-08: the notices reach them) |
| B-120 | One watchdog per session: the notifier acts only on its own session's watchdog | before the user runs two team sessions at once (no sessions overlapped in R-08's window) |
| B-129 | Re-spike and adopt level 2 of the workflow engine (ADR-35) | a retro after R-09 shows the lead share above 50% with 6 or fewer BUILD calls per maker task group (ADR-35 rule 4 a); then it runs the re-spike |
| B-132 | Move the pipe, time-zone and configuration-file rules out of failure-reporting | a change adds a requirement to the failure-reporting spec, or the user asks |
| B-134 | The QA runner sets the clock to an exact instant | a change's scenarios turn on an exact local time (a default time, a reminder at its due instant, a day boundary), or a change edits `scripts/qa_lib/clock_shim.py` |
| B-142 | Run the gates on GitHub Actions | the user asks, or the first outside pull request arrives |

## Not yet placed

None.

## Changes to this plan

The latest first. Earlier entries, from 2026-11-27 on, are in the versions of this file at
commits d68597a, 76bd701 and 3a4335d (`git show 3a4335d:PLAN.md`).

- 2026-12-07, after the whole-spec review (the user): close-spec-review-findings-3 (B-154, F-01 to F-10 of docs/reviews/spec-review/2026-12-07-all.md) placed first as wave 11; the research's skills wave renumbered 12, its order unchanged.

- 2026-12-07, research-team-skills' CLOSE (the user, at G2): research-team-skills done (7bc0630); wave 11 added (renumbered 12 after the whole-spec review) from the research's seven proposals (B-146 to B-152) and three skills the Lead named when asked what is still missing (B-144, B-145, B-153), in the user's order: the skill-authoring skill first (top priority), the adoption skill second (high), then the proposals in rank order, then the debugging research; none parked.

- 2026-12-07, grooming after light-lane wave 9 (the user approved): research-team-skills (B-143) placed as wave 10, next; B-142 parked until the user asks or the first outside pull request arrives; the user accepted the kernel tests' growth of about 9 s (fix-kernel-test-timeouts); the backlog holds no product work and the user named none; nothing dropped or merged.

- 2026-12-07, close of light-lane wave 9 (unattended under L-66): keep-tests-off-real-records (fc5d6ae), fix-kernel-test-timeouts (b458765) and print-retro-figures (ccb5a56) done and pushed; the three cost $17.85 (agents $7.53: 1.44, 1.09 and 5.00; the Lead's session $10.32) against $10-22, and took about 81 minutes against 60-120; no backlog item added; the grooming is due because no planned change is left.

- 2026-12-07, CLOSE of publish-on-github: done (24e7191, $8.51, 28 min, under its estimate of $10-20 and 40-90); the repository is public at https://github.com/ashapochka/tq and the project folder is now ~/prj/tq; keep-tests-off-real-records next; no placements, no revised estimates.

- 2026-12-07, PROPOSE of publish-on-github: in progress; estimate raised to $10-20, 40-90 min (two sessions, the clean-clone gate run, the user's rename in between); B-142 (CI on GitHub Actions, the user's "not now") added, not yet placed.

- 2026-12-07, grooming after retro R-09 (the user approved): B-140, B-137 and B-141 placed as light-lane wave 9 (rows 44 to 46) after publish-on-github, which stays next; the user accepted the kernel tests' growth of about 5 s (14.8 s at R-08, about 20 s on rerun; ADR-33, RK-29), rechecked at R-10; the UX reviewer stays on opus / medium (the user: the down step would put it below opus); nothing dropped, merged or parked.

- 2026-12-07, CLOSE of move-team-scripts: done (080cfce, $30.84, 67 min, under its estimate of $34-60 and 90-180); publish-on-github next; no backlog item added; B-140's trigger fired (the change touched scripts that write run records: agent_costs.py, suite_times.py), so it goes to the grooming after retro R-09, which is due (8 archives).

- 2026-12-05, CLOSE of move-team-records: done (33a24d2, $30.32, 81 min); at G2 the user chose that the scripts read the record folders from the map; B-139's estimate raised for three carried points; B-140 added, not yet placed; move-team-scripts next.
- 2026-12-05, PROPOSE of move-team-core: split in two by the user (move-team-records,
  move-team-scripts); B-45 in move-team-records, B-139 (new) in move-team-scripts.

- 2026-12-05, CLOSE of separate-team-core: done (51cd43e, $22.01, 38 min); move-team-core next.

- 2026-12-05, PROPOSE of separate-team-core: the user split the physical move into
  move-team-core (B-45) and chose one map (B-138, ADR-37 proposed); B-121, B-133 and B-138 in
  separate-team-core.

- 2026-12-05, CLOSE of split-test-sets: done (7090380, $25.76, 48 min); separate-team-core
  next; B-137 added at VERIFY and left under Not yet placed (1 item, no grooming due); ADR-36
  accepted, superseding ADR-26; RK-36 added.

- 2026-12-04, the light-lane fixes fix-racy-review-diff-test (6f51d99) and
  narrow-architecture-trigger (3338d72) done; the user decided at its start that a uv.lock
  change alone does not fire the trigger; split-test-sets next; no backlog item added.

- 2026-12-04, grooming after move-tests-into-areas (the user approved): B-136 and B-135 as
  light-lane rows 40 and 41 before split-test-sets; B-133 joins separate-team-core; B-134
  parked until a change turns on an exact local time or edits the clock shim.

- 2026-12-04, CLOSE of move-tests-into-areas: done (dc47419, $17.51, 38 min); split-test-sets
  next with the area rule first (RK-35); B-135 and B-136 added at VERIFY; four items
  unplaced, so a grooming is due.

- 2026-12-04, PROPOSE of split-test-sets: the user chose top-level area folders and set runs
  for the makers too, and split the change in two: move-tests-into-areas (B-123, B-126) first,
  then split-test-sets (B-98).

- 2026-12-04, the light-lane fixes of wave 7, unattended (L-62): show-red-import-error
  (e2197c3), trim-review-diff (22008f8) and warn-unread-transcripts (5af06a9) done;
  split-test-sets next, left to the user; no grooming due (2 items unplaced).
- 2026-12-04, CLOSE of close-spec-review-findings-2: done (d7f8de3, $12.69, 26 min);
  show-red-import-error next; B-133 (BUILD) and B-134 (QA) wait unplaced; the user
  authorized the rest of wave 7 but split-test-sets as an unattended run (L-62).

- 2026-12-04, grooming after the whole-spec review of 2026-12-04 (the user approved):
  B-131 (F-01 to F-12) placed first as close-spec-review-findings-2, the product first
  (L-46); B-130 placed in the light lane as warn-unread-transcripts after
  trim-review-diff; B-132 (F-13) parked until failure-reporting gains a requirement, kept
  out of B-131's change (the user's deferral). Nothing dropped or merged.

- 2026-12-04, decide-engine-level-2 done (0d59c7a; about $7.87 and 17 minutes, under its
  estimate of $10-20 and 30-60): ADR-35 keeps level 2 deferred; B-129 (its comeback,
  ADR-35 rule 4) parked; B-130 (harvest warns about transcripts it does not read) waits
  under Not yet placed. The To-do line recomputed from the rows; show-red-import-error is
  next.

- 2026-12-03, grooming after retro R-08 (3a4335d; the user approved): the user swapped the
  waves: "before separating the team core it is logical to actually do wave 8 to get the
  team in a better condition before making it reusable", so the Lead's and the gate's speed
  is wave 7, worked first, and the team's records and reach (separate-team-core,
  publish-on-github) is wave 8, with its done rows. B-128 (a drafting agent for the Lead's
  drafting and bookkeeping; the Lead's share was 70% at R-08) added and placed first as
  delegate-lead-drafting (the user's correction, L-61). B-127 placed in the light lane as
  trim-review-diff. B-125 closed: the user set the target, at most 50%, in
  `docs/team/kpis.md`. B-115, B-116 and B-120 re-parked with new comeback conditions. The
  QA engineer stays on haiku / high (the user). Nothing dropped or merged.

- 2026-12-03, add-team-kpis done (618092a; $28.16 and 90 minutes, inside its estimate of
  $18-34 and 45-95; the first G2 stood at $20.05 and 47 minutes, then the user's look at
  the notebook added a third task group, its presentation, L-59 and L-60). B-126 joins
  split-test-sets (it reworks the runner's kernel tests; estimate revised to $23-42 and
  60-120); B-125 stays unplaced until a retro has the Lead's-share trend to set a target
  from. separate-team-core is next, after retro R-08.

- 2026-12-03, grooming after notebook-analytics (4 items unplaced; the user approved):
  B-124 joins add-team-kpis (the KPIs and the outlier review both report at retros, from
  the notebook); B-123 joins split-test-sets (the gate's speed); B-122 becomes the
  light-lane row show-red-import-error in wave 8; B-120 is parked until R-08, one of its
  triggers. Nothing dropped or merged.

- 2026-12-03, notebook-analytics done (7303a70; $36.72 and 95 minutes, inside its
  estimate); add-team-kpis is next; B-123 (fewer kernel starts, the accepted 7.0 s growth
  of the gate) and B-124 (the user: optimize the outliers the charts show, gradually, from
  R-08 on) wait under "Not yet placed", 4 items, so a grooming is due.

- 2026-12-03, shorten-lock-waits done in the light lane (c6a02af; the pack 126-130 s, from
  178-189 s); the code review found it against ADR-28 rules 1 and 3, and the user chose a
  new decision, ADR-32 (proposed); wave 6 is done and notebook-analytics is next; B-122
  (the red verdict's import error, the Lead's red check) waits under "Not yet placed", 2
  items, so no grooming is due.

- 2026-12-02, fix-red-and-guard-commands done in the light lane (25a544e; the devops
  engineer's first ops runs, two code reviews, 5 findings fixed); B-94 narrowed by the
  review's F-01: pytest cannot run a node id inside a module that fails at import, so such
  a module is given by its path and the `red` task says so; shorten-lock-waits next; no
  backlog item added.

- 2026-12-02, CLOSE of add-devops-engineer: done (5914d7e; $26.06 against $28-48, 34 min
  against 80-150; ADR-31 accepted, RK-26 to RK-28 in the register; the spec reviewer
  calibrated after a third seeded run); fix-red-and-guard-commands next, its `red` task
  fix the devops engineer's first ops run and its guard fix the Lead's; B-90's target of
  $0.80 or less a code-review run is measured at the next change and at retro R-08; no
  backlog item added, so no grooming is due.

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
