# Acceptance: close-spec-review-findings-3

## Outcome

No product behavior changed. The specs now agree with each other and with what `tq` does in the ten places the whole-spec review of 2026-12-07 found (B-154): help words after `add`'s `--` are a title; a storage failure exits with status 1 in every spec; a due expression whose first words read as a due time names those words, with or without title words before `--due`; several unknown IDs in the task ID form are named once each, with or without `--due`; repeated IDs count towards the 1000-ID limit; a data location that cannot be entered is refused before the title prompt, and a file that is not a task database is reported after it; a removed due time is not reminded; plain `tq watch` creates the task database; `--due 09:00` at 09:00 means tomorrow. Each is now a scenario with a test that a mutation of the code turns red. At archive the Lead sets due-preview's Purpose to "due expression" and failure-reporting's to "exit status 1".

## Demo

Run on a throwaway data directory (`XDG_DATA_HOME=$(mktemp -d)`); the accepted forms are shortened here.
```
$ tq add -- -h
added #1  -h
[exit 0]
$ tq add call --due fri 5pm dentist
tq: Unrecognized due time 'fri 5pm dentist'. Use <the accepted forms>. Only 'fri 5pm' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.
[exit 1]
$ tq 8 7 8 --due +1h
tq: There is no task #8. There is no task #7.
[exit 1]
$ tq list
#1  -  -  -h
```

## Gates

The final full gate run (after the last fix):

```
ok    uv sync                 Checked 66 packages
ok    ruff check              All checks passed!
ok    ruff format --check     936 files already formatted
ok    mypy                    Success: no issues found in 152 source files
ok    pytest --cov            5621 passed in 61.99s | TOTAL 7046 statements, 0 missed, 1806 branches, 0 partial, 100%
ok    traceability            Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

Earlier runs: the `verify` task passed 7 of 7 with 5621 passed; the `fixes` task passed 7 of 7
(its first attempt failed 1 gate, 5620 passed: `test_the_real_run_log_is_consistent`, a bad run
heading in R-52, fixed by the Lead).

QA: scripted pass 211 of 211 passed (135 s); `qa-end` pack 218 of 218 passed (133 s); `fixes`
pack 218 of 218 passed (137 s); defect check 0 open, 0 blocking.

Mutations (D3): 10 run, 10 killed.
- help words after `add --` -> `test_help_words_after_the_separator_of_add_are_a_title` failed.
- due words named, both sides of the title -> 2 tests failed.
- data location checked before the prompt -> 1 failed.
- bad database reported before the prompt -> 1 failed.
- unknown IDs deduplicated -> 2 failed.
- limit counts every ID -> 1 failed.
- `--due none` clears the due time -> 1 failed.
- plain watch opens the database -> 1 failed.
- time equal to now is tomorrow -> 1 failed.
- storage failures exit 1 -> 15 failed.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (1 run) | opus / medium | 5 minor | 5 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | round 1: 6 minor; round 2: 2 minor | 8 | 0 | 0 | 0 (plus one "seen in passing" note, dismissed: see Findings) |
| qa-engineer (R-52) | haiku / high | no defects; 4 observations | 1 (Obs 4) | 1 (Obs 1: B-134 comes back) | 0 | 2 |

No architecture review (no TRIGGER), no UX review (no user-visible text changed), no prompt
audit (no instruction file changed).

## Findings

Spec review of the deltas (`docs/reviews/spec-review/2026-12-07-close-spec-review-findings-3.md`):
- F-01 spec-reviewer | minor | auto-fix: the data location's folder in the GIVEN reworded to failure-reporting's wording.
- F-02 spec-reviewer | minor | auto-fix: overlap with due-expressions' accepted-forms error; the requirement says "due-expressions' error, ending with".
- F-03 spec-reviewer | minor | auto-fix: "Due words before the title without a separator" checked only `--`; now checks the exact ending.
- F-04 spec-reviewer | minor | auto-fix: "first words" became "longest such run of words".
- F-05 spec-reviewer | minor | auto-fix: new scenario for several unknown IDs with `--due`.

Code review, round 1:
- F-01 code-reviewer | minor | auto-fix: duplicate "exits with status N" step in `steps_command_line.py` deleted.
- F-02 code-reviewer | minor | auto-fix: lookahead stderr step in `steps_by_id.py` replaced by one generic step; the special one in `steps_failures.py` deleted.
- F-03 code-reviewer | minor | auto-fix: dead "exits with a non-zero status" step in `steps_common.py` deleted.
- F-04 code-reviewer | minor | auto-fix: `failure_reporting.feature` description reworded to exit status 1.
- F-05 code-reviewer | minor | auto-fix: "no task is created" restored permissions silently; shared helper and docstring.
- F-06 code-reviewer | minor | auto-fix: design D3 said `cli.main` for plain watch; the Lead corrected D3.
- Seen in passing | dismissed: "AND exits with status 1" with no subject; it keeps the wording the main scenario already had ("exits with a non-zero status") with only the status changed, which the existing contract uses.

Code review, round 2 (on the fixes diff; both fixed before G2, no third review):
- F-01 code-reviewer | minor | auto-fix: stray "status" in the `failure_reporting.feature` description after the F-04 rewording.
- F-02 code-reviewer | minor | auto-fix: the restore loop still appeared twice; now a `Surroundings.restore_permissions` method. Both round 2 fixes refactor test helpers with no new assertion: the proof is the gate run (no mutation applies).

QA (R-52): no defects; QA-219 to QA-225 added.
- Observation 1 (runner cannot set an exact instant; "Time of day equal to now" not covered in QA): fires parked B-134's comes-back condition ("a change's scenarios turn on an exact local time"); at CLOSE B-134 moves to "Not yet placed".
- Observation 2 (no repeat placeholder for 1001 IDs): dismissed; one scenario in 225 needs it, and a runner feature is not worth it (L-46).
- Observation 3 (file unchanged and database exists are not observable in QA): dismissed; the behavior tests check both in-process.
- Observation 4 (QA-125's origin said non-zero): fixed by the Lead.

Process findings:
- F-01 process | minor | QA's run entry R-52 had a free-text commit field in its heading, which failed the run-log check (`test_the_real_run_log_is_consistent`) in the `fixes` task; the Lead fixed the heading.
- F-02 process | minor | Lead's share of cost 50%, at its limit (cause under Team cost).

Watchdog: ran for every unattended stretch (G1 to G2, and INTAKE to G1); notices: none failed.

Reinstalls: none

## Maker edits to watched paths

None. The `report` task's two watched-paths steps (changed and new) list no file.

## Decisions for you

None. One note: QA could not pin "Time of day equal to now" because its runner cannot set the clock to an exact instant. That fires the comes-back condition of parked B-134 ("a change's scenarios turn on an exact local time"), so at CLOSE B-134 moves from Parked to "Not yet placed" for the next grooming. The behavior test covers the scenario in the meantime.

## Team cost

Agents of this change:

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,335,714 | 1.40 | 0.70 |
| drafter | claude-sonnet-5-5 | medium | 1 | 1,494,808 | 0.68 | 0.68 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 7,127,620 | 1.35 | 1.35 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 668,132 | 0.73 | 0.73 |
| test-engineer | claude-sonnet-5-5 | low | 5 | 2,618,115 | 1.14 | 0.23 |

Total 5.30 over 10 runs.

Lead session (`67388f63-df41-4de0-a9bd-d3bf4ec7b4ed`): $5.37 (14,199,767 tokens, claude-opus-5-5, high). The first call held 45,543 tokens of context.

Change KPIs, as printed (targets: `docs/team/kpis.md`):

```
- Turnaround: 37 min from G1, estimate 30-75: met
- Cost per change: $10.67 (agents $5.30, Lead session $5.37), estimate $12-26: met
- Escaped defects: counted at retros, once found
- QA pack time: 134 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 17.7 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 50%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 10 runs: met (≤ 10%)
```

Lead's share of cost: 50%: not met: the agents' runs were small ($5.30 over 10 runs) while the Lead ran the INTAKE probes, the ten mutations and three triage rounds itself; the share sits at the 50% limit.

Work per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-154 | code-reviewer | 2 | 1.40 | - | 8 (8 minor) | 0 |
| B-154 | drafter | 1 | 0.68 | - | - | 10 |
| B-154 | qa-engineer | 1 | 1.35 | - | - | 8 |
| B-154 | spec-reviewer | 1 | 0.73 | - | 5 (5 minor) | 0 |
| B-154 | test-engineer | 5 | 1.14 | 1.1, 2.1, 3.1 | - | 19 |

Total 5.30 over 10 runs.

Estimate against actuals:
- **Size:** medium, as estimated.
- **Cost:** $10.67 against $12-26 (under the range).
- **Time:** 37 min from G1 against 30-75 (inside).

## Tier changes

None.
