# Acceptance: close-spec-review-findings-2

## Outcome

`tq` itself is unchanged. Its specs now state what it already did in the cases the
whole-spec review of 2026-12-04 found undecided (F-01 to F-12, B-131), and each of those
cases has a test that fails when the behavior changes:

- `tq add ... --due` with no due words is a usage error, status 2, and stores nothing.
- The task ID form names an unknown ID without leading zeros (`tq 0`, `tq 007`, a very long
  ID, and with `--due`).
- At exactly 09:00, `today` without a time is refused as already passed; `midnight` is the
  next 00:00; `watch --once` at exactly a due time reminds the task.
- A changing command waits up to five seconds for another program's write lock (now a
  task-storage requirement), and `dup` and rescheduling keep their change when the reader
  of their output goes away.
- Rescheduling refuses unknown IDs first, then tasks in the bin, then done tasks.
- Wording: one term, "due expression"; the interrupted-add scenario is concrete; "a task
  database that an earlier run of this version of `tq` has already opened".

At CLOSE, five scenario names change from "due value" to "due expression" and the Purposes
of failure-reporting and task-storage are reworded (tasks 4.3).

## Demo

Throwaway data directory, 2026-12-04 about 10:00 local time:

```
$ tq add call --due
usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
tq add: error: argument --due: expected at least one argument      (status 2)
$ tq 0
tq: There is no task #0.                                            (status 1)
$ tq 007 --due +1h
tq: There is no task #7.                                            (status 1)
$ tq add first; tq rm 1
added #1  first
removed #1  first  (restore with: tq restore 1)
$ tq 1 7 --due +1h
tq: There is no task #7.                                            (status 1)
$ tq add backup --due midnight
added #2  backup  (due Sat 5 Dec 00:00)
$ tq dup 2 | head -0
$ tq list
#2  -  Sat 5 Dec 00:00  backup
#3  -  -                backup
```

## Gates

The gate command after the last fix (inside the final `fixes` task):

```
ok    uv sync                 Checked 66 packages
ok    ruff check              All checks passed!
ok    ruff format --check     828 files already formatted
ok    mypy                    Success: no issues found in 145 source files
ok    pytest --cov            5104 passed in 49.38s | total coverage 100.00% (required 100.0%)
ok    traceability            Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

Earlier runs: round 1 run 1 failed 2 gates (the report-title rule and L-62 naming the
product), both fixed; round 1 run 2 passed 7 of 7 with 5104 passed; the `fixes` task
(above) passed 7 of 7 with 5104 passed and 100% coverage.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (1 run) | opus / medium | 8 minor | 8 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | round 1: 7 minor; round 2: 1 minor | 8 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | round 1: 4 minor; rerun: none | 4 | 0 | 0 | 0 |
| qa-engineer (R-46) | haiku / high | no defects; 3 observations | – | 1 (B-134) | 0 | 2 |

## Findings

Spec review of the deltas (`docs/reviews/spec-review/2026-12-04-close-spec-review-findings-2.md`):
- F-01 spec-reviewer | minor | auto-fix: watch exception added to the wait requirement.
- F-02 spec-reviewer | minor | auto-fix: task-list and task-purge point to task-storage's wait requirement.
- F-03 spec-reviewer | minor | auto-fix: two task-show scenarios added (very long ID, 007 with `--due`).
- F-04 spec-reviewer | minor | auto-fix: the interrupted-add WHEN says "killed while it writes the task".
- F-05 spec-reviewer | minor | auto-fix: task-storage Purpose edit at archive (task 4.3).
- F-06 spec-reviewer | minor | auto-fix: scenario "Unknown ID refused by reschedule before a task in the bin".
- F-07 spec-reviewer | minor | auto-fix: three command lines in "Due option without a value refused by add".
- F-08 spec-reviewer | minor | auto-fix: "an earlier run of this version of tq".

Code review, round 1:
- F-01 code-reviewer | minor | auto-fix: the busy-for-a-moment Given keeps a 5 s timeout and releases at 0.3 s.
- F-02 code-reviewer | minor | auto-fix: the e2e lock holder simplified to sleep plus rollback.
- F-03 code-reviewer | minor | auto-fix: `take_write_lock` reused (keywords `shorten_timeout`, `release_from_timer`).
- F-04 code-reviewer | minor | auto-fix: the duplicate usage-error step deleted, the existing regex widened.
- F-05 code-reviewer | minor | auto-fix: a separate When for the reschedule closed-pipe shape.
- F-06 code-reviewer | minor | auto-fix: the killed writer's title passed as an argument.
- F-07 code-reviewer | minor | auto-fix: the same as prompt audit F-04 (probe rule into PROPOSE step 2).

Code review, round 2:
- F-01 code-reviewer | minor | auto-fix: the merged usage-error step kept the weaker check; it now checks the command's usage line, proved by the mutation `prog=f"{program} add"` -> `prog=program`, caught.

Prompt audit, round 1 (round 2: none):
- F-01 prompt-auditor | minor | auto-fix: the design's Interview records the user's choices.
- F-02 prompt-auditor | minor | auto-fix: roster: one harvest after the fourth commit, `report --change` plus `work --item`.
- F-03 prompt-auditor | minor | auto-fix: roster: light-lane commits end with "Decisions made for you:", "fourth change is committed".
- F-04 prompt-auditor | minor | auto-fix: PROPOSE step 2 probe rule (L-62).

QA (R-46): no defects; QA-213 to QA-218 added. Scripted pass before: 205 of 205 passed;
`qa-end` pack 211 of 211 passed, 0 open, 0 blocking; `fixes` pack 211 of 211 passed.
- Observation 1 (medium, tooling): the QA runner sets the clock to an exact instant -> backlog B-134.
- Observation 2 (low): dismissed; the usage text is argparse's, pinned as QA-028 does.
- Observation 3 (low): dismissed; midnight's day is covered by the behavior test.

Mutations: 13 run, 13 caught; 6 rerun after the fix round, 6 caught; 1 round-2 proof,
caught.

Watchdog: the watchdog ran for every unattended stretch; no notice failed.

Reinstalls: none. Overruns: none.

## Maker edits to watched paths

None. The `report` task's two watched-paths steps (changed and new) list no file.

## Decisions for you

None: no ADR and no register entry was proposed.

## Decisions made for you

Each taken under L-62: reversible and inside the wave.

1. F-04 and F-06 of the whole review became ADDED requirements (task-show's unknown IDs,
   task-storage's five-second wait): the MODIFIED texts were near OpenSpec's 500-character
   limit. Recommendation taken: ADDED, because it keeps each requirement under the limit.
2. The five-second wait lives in task-storage, not failure-reporting, so parked B-132 is not
   triggered. Taken because the spec review of 2026-12-04 (F-13) already found
   failure-reporting too broad.
3. Five scenario renames and two Purpose edits happen at CLOSE, with a test-engineer run
   renaming the Gherkin scenarios: OpenSpec cannot rename a scenario or change a Purpose in
   a delta, and the traceability check needs both sides renamed at once.
4. The interrupted-add scenario is proved by a test-side mutation (the database damaged
   after the kill): SQLite's commit makes the add atomic, not a line of `tq`.
5. The spec-review report is titled with the scope `close-spec-review-findings`, the only
   form the report-name rule accepts for a change name ending in `-2`; B-133 records the
   gap.
6. QA's medium observation (no absolute clock in the QA runner) went to the backlog as
   B-134; the exact-time rules are covered by the behavior tests and their mutations.

## Team cost

Agents of this change:

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 965,469 | 1.27 | 0.63 |
| drafter | claude-sonnet-5-5 | medium | 1 | 4,802,035 | 1.36 | 1.36 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 781,583 | 0.96 | 0.48 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 3,136,333 | 0.21 | 0.21 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 628,176 | 0.82 | 0.82 |
| test-engineer | claude-sonnet-5-5 | low | 5 | 1,530,342 | 0.91 | 0.18 |

Total 5.52 over 12 runs.

Lead session (`4ae3f882-92d5-4d85-b00b-a3259adbd6c5`): $7.17 (19,464,645 tokens, claude-opus-5-5, high). The first call held 45,409 tokens of context.

Change KPIs, as printed (targets: `docs/team/kpis.md`):

```
- Turnaround: 26 min from G1, estimate 30-75: met
- Cost per change: $12.69 (agents $5.52, Lead session $7.17), estimate $12-26: met
- Escaped defects: counted at retros, once found
- QA pack time: 130 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 3.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 56%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 12 runs: met (≤ 10%)
```

Lead's share 56%: the Lead's session also carried the unattended run's setup (the interview, the roster entry, L-62), ran the probes and the 14 mutations itself, and triaged three review rounds; the Lead session figure is the session total so far, which the three light-lane fixes of this run will share.

Work per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-131 | code-reviewer | 2 | 1.27 | - | 8 (8 minor) | 0 |
| B-131 | drafter | 1 | 1.36 | - | - | 15 |
| B-131 | prompt-auditor | 2 | 0.96 | - | 4 (4 minor) | 0 |
| B-131 | qa-engineer | 1 | 0.21 | - | - | 4 |
| B-131 | spec-reviewer | 1 | 0.82 | - | 8 (8 minor) | 0 |
| B-131 | test-engineer | 5 | 0.91 | 1.1, 2.1, 3.1 | - | 20 |

Total 5.52 over 12 runs.

Estimate against actuals:
- **Size:** medium, as estimated.
- **Cost:** $12.69 against $12-26 (inside).
- **Time:** 26 min against 30-75 (below the range: shorter, no software-engineer run and parallel test runs).

## Tier changes

None.

Accepted by the Lead under L-62.
