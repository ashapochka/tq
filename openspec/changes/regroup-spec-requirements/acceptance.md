# Acceptance: regroup-spec-requirements

## Outcome

tq behaves as before; its contract is easier to find. Five rules that sat in the wrong spec
or in two specs now have one home each: the closed-pipe exit (141) and the damaged
configuration file are in program-help beside the interrupt (130); the unknown-`TZ` warning
is in due-expressions; both upgrade guarantees are in task-storage; task-rescheduling points
to task-show for the unknown-ID line. task-show now names `-h`, and task-reminders states
that `tq watch --once` creates nothing. Three new scenarios and one added check pin behavior
that held but was not tested (`tq 1 -h`; a quick check in an empty data location; the `TZ`
warning before an error; a quick check's empty standard error).

## Demo

Not a product change (no behavior changes), so no expert demo. The three newly specified
behaviors, on a throwaway data directory, 2026-12-10T17:54Z:

```
$ tq watch --once   # data location exists, no tq.db
[exit 0]  files: 0
$ tq 1 -h | head -1
usage: tq ID [ID ...] [--due WORD [WORD ...]]
[exit 0]
$ TZ=Nowhere/Land tq when blah
tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.
tq: Unrecognized due time 'blah'. Use YYYY-MM-DD HH:MM (...)
[exit 1]
```

## Gates

Full gate (the second `fixes` task, after the last edit):
- ok ruff check: All checks passed!
- ok ruff format --check: 1123 files already formatted
- ok mypy: Success: no issues found in 179 source files
- ok pytest --cov: 6572 passed in 39.20 s; 100% coverage
- ok traceability: every checked spec scenario has a Gherkin scenario
- ok openspec validate: 16 passed, 0 failed

7 of 7 gates passed.

Earlier runs:
- verify task: 7 of 7 gates passed; pytest 6572 passed in 39.23 s, 100% coverage; no architecture TRIGGER.
- first `fixes` task: 6 of 7 gates; pytest 6572 passed but coverage 99.98% (`scripts/team/team_lib/review_counts.py:86` missed, a line only the team-analytics notebook kernel run reaches; not this change). A plain rerun of the gate passed 7 of 7 at 100%.

QA:
- Scripted pass (qa-start): 228 of 230 selected, 228 passed; QA-236 and QA-237 added and passed.
- Pack (qa-end and the second `fixes` task): 230 of 230 passed in 119-120 s.
- Defect check: 0 open, 0 blocking.

Mutations (the Lead's red checks, BUILD step 2; each restored, `git status --short src` empty after each): 4 run, 4 killed.
- M1 `src/tq/storage/reminders.py:55` `db_path.exists()` to `db_path.parent.exists()`: caught by "A quick check creates no task database in an existing data location".
- M2 `src/tq/cli/parsers.py:74` ID-form parser with `add_help=False` and `--help` only: caught by "Short help for the task ID form"; the control test "Help for the task ID form" still passed.
- M3 `src/tq/cli/__init__.py:84-86` warning moved after the error line: caught by "Unknown time zone warned about before an error".
- M4 `src/tq/cli/watch.py:128` `print("x", file=sys.stderr)` after `_check`: caught by "A quick check creates no database" (`assert 'x\n' == ''`).

The multiset check (task 2.1): the (name, body) pairs of every feature file are the same before and after the move, but for the three new scenarios (455 before, 458 after).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 7 | 5 | 2 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 4, plus 2 seen in passing | 5 | 0 | 0 | 1 |
| qa-engineer | haiku / high | 0 | 0 | 0 | 0 | 0 |

## Findings

Spec-reviewer (report: `docs/reviews/spec-review/2026-12-10-regroup-spec-requirements.md`):
- F-01 spec-reviewer | minor | coverage-gap | auto-fix: new scenario "A quick check creates no task database in an existing data location"; mutation M1 caught.
- F-02 spec-reviewer | minor | coverage-gap | auto-fix: new scenario "Short help for the task ID form"; mutation M2 caught.
- F-03 spec-reviewer | minor | overlap | backlog B-194: OpenSpec refuses a MODIFIED block that drops a scenario, so the move needs a requirement removed and added again.
- F-04 spec-reviewer | minor | ambiguous-wording | auto-fix at CLOSE: scenario "Upgrade interrupted" is renamed "Priority upgrade interrupted" right after the archive (task 2.6); a rename before the archive would fail traceability.
- F-05 spec-reviewer | minor | coverage-gap | auto-fix: new scenario "Unknown time zone warned about before an error"; mutation M3 caught.
- F-06 spec-reviewer | minor | coverage-gap | backlog B-195: a running watch whose reader goes away needs its own probe of the loop.
- F-07 spec-reviewer | minor | stale-purpose | auto-fix at CLOSE: task-completion's Purpose drops "without risk to the tasks already stored" (design D4).

Code-reviewer (first run):
- F-01 code-reviewer | minor | rule-violation | auto-fix: ADR-22 gains a dated line saying rule 7 is now specified in program-help.
- F-02 code-reviewer | minor | rule-violation | auto-fix: the proposal's Impact line.
- F-03 code-reviewer | minor | readability | auto-fix by the test engineer: the first-line step in `steps_due.py` asserts plainly.
- F-04 code-reviewer | minor | simplification | auto-fix by the test engineer: `steps_reminders.py` drops an assertion that could not fail.
- Seen in passing, stderr of "A quick check creates no database" unchecked | auto-fix: the delta and the Gherkin gain "And standard error is empty"; mutation M4 caught.
- Seen in passing, failure-reporting's QA tags may be stale | dismissed: stale tags only widen the QA selection, no harm.
- Rerun: no findings. It confirmed F-01 to F-04 and the stderr line fixed. Its two "seen in passing" notes are dismissed: QA-237's tags `args` and `list` are among task-show's areas in `qa/areas.json`, so it is selected; the runner's lack of a directive for an existing, empty data location is covered by the behavior test "A quick check creates no task database in an existing data location", and adding runner directives is harness work kept small (L-46).

QA engineer (R-70): 0 defects. Gap 2 (`watch --once` in an existing empty data location) cannot be covered by the runner's directives; the behavior test covers it. Baseline unchanged; run log ok.

Process:
- process | minor: the first `fixes` task failed one gate on coverage (99.98%, `review_counts.py:86`, reached only by the notebook kernel run); a plain rerun passed 7 of 7. Recorded on B-189 as seen again.
- Watchdog: started before the first step and ran through every unattended stretch; the `Start: adhoc` notice was sent. No notice failed.
- Overruns: none (0 of 7 runs over their time box).
- Reinstalls: none.

## Maker edits to watched paths

None. The report task's two watched-paths steps (changed and new) listed no files.

## Decisions for you

None.

## Decisions made for you

- The spec review's F-04 (rename "Upgrade interrupted"): taken as a rename at CLOSE, right
  after the archive, in the main spec and its Gherkin title together, since a rename before
  the archive fails the traceability gate. Reversible: one name in two files.

## Team cost

Agents, change regroup-spec-requirements (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,248,515 | 1.16 | 0.58 |
| drafter | claude-sonnet-5-5 | medium | 1 | 1,926,751 | 0.87 | 0.87 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 2,236,550 | 0.05 | 0.05 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 445,843 | 0.69 | 0.69 |
| test-engineer | claude-sonnet-5-5 | low | 2 | 1,611,466 | 0.59 | 0.30 |

Total 3.36 over 7 runs

Lead session (run 9aaf3c1e-876e-4c83-a8ce-d3de947e7a27; first call: 47,011 tokens of context):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 21,928,729 | 7.82 | 7.82 |

Total 7.82 over 1 runs

Change KPIs:
KPIs of regroup-spec-requirements (targets: docs/team/kpis.md)
Lead: $7.33, this change's part of session 9aaf3c1e ($7.82 in all)
- Turnaround: 19 min from G1, estimate 15-30: met
- Cost per change: $10.69 (agents $3.36, Lead $7.33), estimate $5-11: met
- Escaped defects: counted at retros, once found
- QA pack time: 120 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 3.0 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 69%: not met (≤ 40%). Cause: the Lead's own triage of two review rounds and four mutation checks on a spec-only change with little maker work; the run's later change shares the session.
- Time-box overruns: 0%, 0 of 7 runs: met (≤ 10%)

Work per backlog item (B-132, B-170 and B-192 each show the same runs, since every run served all three):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-132 | code-reviewer | 2 | 1.16 | - | 4 (4 minor) | 0 |
| B-132 | drafter | 1 | 0.87 | - | - | 12 |
| B-132 | qa-engineer | 1 | 0.05 | - | - | 5 |
| B-132 | spec-reviewer | 1 | 0.69 | - | 7 (7 minor) | 0 |
| B-132 | test-engineer | 2 | 0.59 | 1, 1.1, 1.2 | - | 13 |

The report printed no line counting runs without a record, so no run is named under Findings.

Estimate against actuals (design: small, $5-11, 15-30 minutes from G1 to G2):
- Size: small, as estimated (9 delta specs, 20 moved and 3 new scenarios, no code).
- Cost: $10.69, inside $5-11.
- Time: 19 min from G1 to G2, inside 15-30.

## Tier changes

None.

Accepted by the Lead under L-73.
