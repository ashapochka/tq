# Acceptance: clarify-spec-wording

## Outcome

Six spec wordings that a test could read two ways now have one meaning, the one tq already has (B-193; the 2026-12-10 review's F-01, F-02, F-05 to F-08):
- due-expressions: every numeric date that does not start with a four-digit year is refused, `25/11` included; a month and day without a year takes the earliest year in which that day exists and is ahead, so `feb 29` is the next leap day; a day missing from its year or from every year (`feb 29 2027`, `feb 30`) is refused as not a real date; "Default time for date-only input" now defers to that rule.
- task-list: `tq list --bin` does not wait for a writer either.
- task-rescheduling: `--due` takes a due expression or `none`; the priority and title stay as they were.
- task-purge: `purge --all` erases only the tasks in the bin when it read them, and a task another purge erased meanwhile stops it with `tq: There is no task #1.`

Seven new scenarios pin these, each proven able to fail by a mutation. No product code changed; the README and the dates convention say the same.

## Demo

On a throwaway data directory (lines cut at 110 characters):

```
# 2026-12-10 20:23 EET, data home <scratchpad>/tmp.8XZSsF7Rh9 (throwaway)
$ tq add review --due 25/11 10:00
tq: '25/11' could be day-month or month-day. Write the date as YYYY-MM-DD, or use a month name, for example 20
(exit 1)
$ tq add leap --due feb 29
added #1  leap  (due Tue 29 Feb 2028 09:00)
(exit 0)
$ tq add leap --due feb 29 2027
tq: 'feb 29 2027' is not a real date and time. Use YYYY-MM-DD HH:MM (for example 2026-11-25 09:00), a day or d
(exit 1)
$ tq add leap --due feb 30
tq: 'feb 30' is not a real date and time. Use YYYY-MM-DD HH:MM (for example 2026-11-25 09:00), a day or date w
(exit 1)
$ tq list
#1  -  Tue 29 Feb 2028 09:00  leap
(exit 0)
```

## Gates

Full gate (`uv run python scripts/run_gates.py`, after the last edit, F-06):
- ok uv sync: Checked 69 packages
- ok ruff check: All checks passed!
- ok ruff format --check: 1133 files already formatted
- ok mypy: Success: no issues found in 179 source files
- ok pytest --cov: 6580 passed in 39.61 s; 100% coverage
- ok traceability: every checked spec scenario has a Gherkin scenario.
- ok openspec validate: Totals: 16 passed, 0 failed (16 items)

7 of 7 gates passed.

Earlier run:
- verify task (before the fixes): 7 of 7 gates passed.
- fixes task (after the first round's fixes; its first run failed one test on the mutation worktree, see Process): 7 of 7 gates passed.

QA:
- Scripted pass (R-71): 230 of 230 passed; QA-238 to QA-241 added and passed.
- Pack (after the fixes): 234 of 234 passed in 123 s.
- Defect check: 0 open, 0 blocking.

Mutations (the Lead's red checks, task 2.1): 6 run, 6 killed.
- MA `dates.py:111` `and "25" not in first`: caught by "Day above twelve ...".
- MB `resolve.py:21` `_YEARS_TO_SEARCH = 2`: caught by "Leap day without a year" and "Leap day given on a leap day after its default time".
- MC `task_store.py:133` `, transaction(self._connection)`: caught by "Listing the bin view ...".
- MD `dates.py:145` `min(day, 28)`: caught by "Month-name date in a year without that day refused".
- ME `dates.py:146` deleted: caught by "Month-name date that never exists refused".
- MF `erasure.py` purge keeps only IDs with a row: caught by "A task erased while purge of the whole bin asks keeps the bin".
- Code review F-02 (worktree): `_YEARS_TO_SEARCH = 8` caught by the new unit row 2096 -> 2104.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (1 run) | opus / medium | 3 | 3 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 6, plus 1 seen in passing | 6 | 1 | 0 | 0 |
| prompt-auditor (1 run) | opus / high | 1 | 1 | 0 | 0 | 0 |
| qa-engineer (1 run) | haiku / high | 0 | 0 | 0 | 0 | 0 |
| mutation, general-purpose (worktree, 1 run) | sonnet / medium | 0 | 0 | 0 | 0 | 0 |

Auto-fixed counts the one seen in passing; the code-reviewer's backlog item (F-05) is counted in its findings, not in auto-fixed. Six findings: F-01 to F-05 of the first run and F-06 of the rerun.

## Findings

Spec-reviewer:
- F-01 spec-reviewer | minor | overlap-or-contradiction | auto-fix: "Default time for date-only input" said "the same date next year"; it now defers to "Month-name dates"; new scenario "Leap day given on a leap day after its default time".
- F-02 spec-reviewer | minor | coverage-gap | auto-fix: month-name dates missing from a year or every year; new sentence and scenarios "Month-name date in a year without that day refused" and "Month-name date that never exists refused".
- F-03 spec-reviewer | minor | coverage-gap | auto-fix: purge --all with a task erased by another purge while it asks; new scenario "A task erased while purge of the whole bin asks keeps the bin".

Code-reviewer (first run):
- F-01 code-reviewer | major | rule-violation | auto-fix by the test engineer (mechanical): duplicate step `_then_error_starts_and_exits`, stacked on `_then_error_starts_with`.
- F-02 code-reviewer | minor | test-weakness | auto-fix by the test engineer: unit row 2096 -> 2104 added; mutation `_YEARS_TO_SEARCH = 8` in a worktree caught.
- F-03 code-reviewer | minor | rule-violation | auto-fix by the Lead: README "to next year" is now "to the next time it comes round (`feb 29` to the next leap year)". Same as QA observation 1.
- F-04 code-reviewer | minor | rule-violation | auto-fix by the Lead: `.claude/rules/dates.md` line 13 reworded.
- F-05 code-reviewer | minor | correctness | backlog B-196: the error "could be day-month or month-day" is untrue for 25/11; a message change is a behavior change outside this change's promise.
- Seen in passing, spec wording | auto-fix: the two month-name refusals checked only the error's start; the spec and the Gherkin now add "and lists the accepted forms".

Code-reviewer (rerun): all five fixes confirmed; one new finding.
- F-06 code-reviewer | minor | rule-violation | auto-fix by the test engineer (second round, no third review): the six older rows of the yearless-date table in `test_resolve.py` get `pytest.param(..., id=...)` from their comments. An id-only change: no assertion changed, so no mutation applies; 7 rows before and after, all passing.

Prompt-auditor:
- F-01 prompt-auditor | minor | stale-reference | auto-fix by the Lead: `dates.md:22` pointed at task-capture for the accepted forms; it now points at due-expressions. No rerun (no code changed).

QA engineer (R-71): 0 defects; QA-238 to QA-241 added, 4 passed. Observation 1 (README leap day) is code-review F-03, fixed. Observation 2 (QA-241 infers no-wait from lock lengths) is informational, no action.

Process:
- process | minor: the F-02 mutation's worktree overlapped the first `fixes` gate run; `test_every_mentioned_decision_exists` walked into `.claude/worktrees/...` and failed (ADR-99 in an archived copy). Worktree removed; rerun passed 7 of 7. Cause: the Lead overlapped a worktree run with a gate run.
- process | minor: the code reviewer's rerun brief named a wrong diff path (`fixes/` as a folder); corrected by message.
- Watchdog: ran for every unattended stretch of the run (started at the run's start); no notice failed.
- Reinstalls: none

## Maker edits to watched paths

None. The report task's two watched-paths steps (changed and new) printed nothing.

## Decisions for you

None. F-05 (the `25/11` message calls the date ambiguous) is B-196, unplaced until the grooming this run ends with.

## Team cost

Agents, change clarify-spec-wording (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 938,744 | 1.08 | 0.54 |
| drafter | claude-sonnet-5-5 | medium | 1 | 394,339 | 0.28 | 0.28 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 198,851 | 0.12 | 0.12 |
| prompt-auditor | claude-opus-5-5 | high | 1 | 148,535 | 0.26 | 0.26 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 2,551,319 | 0.18 | 0.18 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 110,373 | 0.45 | 0.45 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 625,549 | 0.39 | 0.13 |

Total 2.76 over 10 runs

Lead session (run 9aaf3c1e-876e-4c83-a8ce-d3de947e7a27; first call: 47,011 tokens of context, below 50,000):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 49,079,018 | 16.40 | 16.40 |

Total 16.40 over 1 runs

Change KPIs:
KPIs of clarify-spec-wording (targets: docs/team/kpis.md)
Lead: $6.74, this change's part of session 9aaf3c1e ($16.40 in all)
- Turnaround: 19 min from G1, estimate 20-40: met
- Cost per change: $9.50 (agents $2.76, Lead $6.74), estimate $5-12: met
- Escaped defects: counted at retros, once found
- QA pack time: 124 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 2.9 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 71%: not met (≤ 40%). Cause: a wording change with no code maker; the Lead ran the six red-check mutations, the triage and every spec and doc edit itself, in a session that also carried the run's first change.
- Time-box overruns: 0%, 0 of 10 runs: met (≤ 10%)

Work per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-193 | code-reviewer | 2 | 1.08 | - | 6 (1 major, 5 minor) | 0 |
| B-193 | drafter | 1 | 0.28 | - | - | 7 |
| B-193 | general-purpose | 1 | 0.12 | - | - | 0 |
| B-193 | prompt-auditor | 1 | 0.26 | - | 1 (1 minor) | 0 |
| B-193 | qa-engineer | 1 | 0.18 | - | - | 3 |
| B-193 | spec-reviewer | 1 | 0.45 | - | 3 (3 minor) | 0 |
| B-193 | test-engineer | 3 | 0.39 | 1.1 | - | 9 |

The report printed no line counting runs without a record, so no run is named under Findings.

Estimate against actuals:
- Size: small, as estimated (4 delta specs, 7 new scenarios).
- Cost: $9.50, inside $5-12.
- Time: 19 min from G1, outside 20-40 (below it: one test-engineer run built all seven scenarios, and no code maker ran).

## Tier changes

None.

Accepted by the Lead under L-73.
