# Acceptance: place-show-and-watch-scenarios

## Outcome
Two spec gaps are closed, and no behavior changed:
- **B-194:** task-show's "Show tasks by ID" now covers the scenario "Unknown ID refused by the ID form". Its text says that a command with an unknown ID prints no task.
- **B-195:** task-reminders' "A watch cut off by a closed pipe has counted its reminders" now says which standard-error line a running `watch` may leave: its start line. `watch --once` prints none. It also says that a running watch finds the reader gone only at its next reminder. Two new scenarios state today's behavior, and behavior tests check both:
  - "Reader goes away from a check of two tasks"
  - "Reader of a running watch goes away"

## Demo
This is not a product change. The probe below, run on a throwaway data directory on 2026-12-11 about 11:27 local time, fixed what the scenario "Reader goes away from a check of two tasks" states:
```
$ tq add first --due "today 11:28"
added #1  first  (due Fri 11 Dec 11:28)
$ tq add second --due "today 11:28"
added #2  second  (due Fri 11 Dec 11:28)
$ sleep 75; tq watch --once 2>two.err | true
pipestatus: 141 0
stderr: (empty)
$ tq watch --once
(nothing)
exit 0
```
An earlier probe gave a running `tq watch | head -1` two tasks due a minute apart. It ended with status 141 at the second task's check. Its standard error held only the start line, and a second `--once` printed nothing.

## Gates
Final run, the `fixes` task (full gate):
- `ok gates 85.0s 7 of 7 gates passed`: pytest 6530 passed, branch coverage 100%; ruff check, ruff format, mypy, traceability and `openspec validate --all --strict` all passed.
- `ok qa scripted pass 238 scenarios: 238 passed, 0 known, 0 failed, 0 fixed?`
- `ok qa defect check 0 open, 0 blocking`

The fixes task's run before this one failed one test, `test_every_mentioned_decision_exists`. It had found the mutation run's worktree, still on disk when the gate started: that test read an archived acceptance report copied into the worktree, which names ADR-99. Once the worktree was removed, the rerun passed. No code was at fault.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 3 | 3 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 5 | 5 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 | 0 | 0 | 0 | 0 |
| general-purpose (mutation run) | sonnet / medium | 0 (4 of 4 caught) | 0 | 0 | 0 | 0 |

## Findings
- spec-reviewer F-01, coverage-gap, minor, auto-fix: "every task of the check" was checked with one task only. I probed it first, then added the scenario "Reader goes away from a check of two tasks".
- spec-reviewer F-02, overlap-or-contradiction, minor, auto-fix: the text deferred to program-help, which allows nothing on standard error but prompts. It now names the start line and no longer defers that part.
- spec-reviewer F-03, ambiguous-wording, minor, auto-fix: task-show's text now says that a command with an unknown ID prints no task.
- code-reviewer F-01, test-weakness, major, auto-fix: the running-watch scenario's last check ran at 08:59, before any task was due, so it could never fail. The When step now moves the world clock to the moment the watch stopped. Mutation M1 (only task #1 marked) is now caught by this scenario and by the two-task one.
- code-reviewer F-02, test-weakness, minor, auto-fix: the 141 step compared only hours and minutes. It now compares seconds too, and mutation M2 (`due_utc < ?`, which stops one check late, at 09:01:30) is caught.
- code-reviewer F-03, contract-drift, minor, auto-fix: a new strict step, "standard error holds only the line ...", worded as the spec. Mutation M4 (an extra blank line on standard error) is caught.
- code-reviewer F-04, contract-drift, minor, auto-fix: the proposal and design D2 now describe both new scenarios and the final standard-error wording.
- code-reviewer rerun F-01, readability, minor, auto-fix (second round): the new step's function is renamed `_then_stderr_is_exactly_line`, with an assertion message and a why-comment. Nothing about the test's behavior changed, so no mutation proof was needed. Mutation M4 already proved the strict step can fail.
- Mutations: 4 run, 4 caught. M3, which catches BrokenPipeError with KeyboardInterrupt, gives exit 0 and is caught by the running-watch scenario.
- QA observation, not a finding: `tq 1 7 2` (one known ID, two unknown) is pinned by no QA scenario, though the behavior matches the spec. It is left for a later QA brief.
- Process, minor: I wrote this acceptance report myself, not through the drafter. Drafting it from the saved outputs would have taken more Lead calls than the small file itself.
- Process, minor: the test engineer's pytest and ruff calls were rewritten by the rtk hook into a form its own hook denies. One fix run could not run its tests; the Lead's red check and the full gate ran them.
- The watchdog (started under explain-numeric-date-refusal) ran for the whole of this change. No notice failed; none was due inside the run.
- Reinstalls: none.

## Maker edits to watched paths
None.

## Decisions for you
None.

## Team cost
Agent cost (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 701,114 | 1.05 | 0.53 |
| drafter | claude-sonnet-5-5 | medium | 1 | 246,152 | 0.20 | 0.20 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 133,394 | 0.13 | 0.13 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 3,719,643 | 0.16 | 0.16 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 146,455 | 0.33 | 0.33 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 996,206 | 0.46 | 0.15 |

Total 2.33 over 9 runs. Lead: $4.75, this change's part of session 916d917a ($14.03 in all). The session's first call carried 47,155 tokens of context.

Change KPIs:
- Turnaround: 20 min from G1, estimate 20-40: met
- Cost per change: $7.08 (agents $2.33, Lead $4.75), estimate $4-10: met
- Escaped defects: counted at retros, once found
- QA pack time: 144 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 3.4 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 67%: not met (≤ 40%). Cause: I did the spec review's triage edits, the probes and this report myself. I also re-read three phase files after a compaction. The agents' share is small, because the change has no code group.
- Time-box overruns: 0%, 0 of 9 runs: met (≤ 10%)

Work records: every run has one.
- B-194 and B-195:
  - code-reviewer: 2 runs, 5 findings.
  - spec-reviewer: 1 run, 3 findings.
  - qa-engineer: 1 run, 4 files.
  - drafter: 1 run, 5 files.
  - mutation run: 1.
- B-195 only: test-engineer, 3 runs, task 1.1.

Estimate against actuals:
- Size: small, as estimated.
- Cost: $7.08, inside $4-10.
- Time: 20 min, inside 20-40.

## Tier changes
None.

Accepted by the Lead under L-73.
