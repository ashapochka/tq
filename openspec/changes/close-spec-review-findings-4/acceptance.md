# Acceptance: close-spec-review-findings-4

## Outcome

No product behavior changed. The specs now say what `tq` already does in the nine places the
whole-spec review of 2026-12-08 found (B-169: F-01 to F-08 and F-12), and in one more the
change's own spec review found:
- an ID of 4400 digits for `tq <ID>` (with or without `--due`) and `dup`;
- `dup`'s ID 0, leading zeros and 20-digit IDs;
- no "put the title first" advice when `dup` or a reschedule gets other words after a due
  time (two new requirements);
- `dup`'s last `--due` wins, and its example of a time writes the ID as a number;
- the reschedule example keeps a repeated ID (the user's G1 choice);
- `purge`'s usage errors and `tq: Nothing erased.` quoted as whole lines;
- `purge` refusing an unknown ID or a task not in the bin, and reporting an empty bin,
  without waiting for a writer;
- titles lined up when `tq 1 2 3` shows tasks in different states;
- a task in the bin past its due time shown `(in the bin)`, not `(overdue)`;
- the ID written `3` or `#3` in every requirement.

There are 15 new and 3 changed scenarios, each with a behavior test that a mutation proved
can fail. QA added 7 scenarios (QA-226 to QA-232).

## Demo

Not a product change (no behavior changed), so no expert demo. These are the probes of
2026-12-08 around 18:00 UTC on a throwaway data directory (design, D1), each the behavior
a new scenario pins:

```
$ tq dup 007
tq: There is no task #7.                                   [exit 1]
$ tq dup 1 --due fri 5pm call
tq: Unrecognized due time 'fri 5pm call'. Use ... Only 'fri 5pm' reads as a due time.   [exit 1]
$ tq 2 2 1 --due today          (after 09:00)
tq: Today at 09:00 has already passed. Give a time, for example: tq 2 2 1 --due today 17:00.   [exit 1]
$ tq purge 1 --all
usage: tq purge [-h] [--all] [-y] [ID ...]
tq purge: error: give task IDs or --all, not both           [exit 2]
$ tq 1 2 4
#1  -  - (done, in the bin)  one
#2  -  Tue 8 Dec 21:57       two
#4  -  -                     four                           [exit 0]
$ tq purge --yes 7              (another program holds the write lock)
tq: There is no task #7.                                   [exit 1, 0.04 s]
```

## Gates

Full gate (`uv run python scripts/run_gates.py`, after the last edit):
- ok uv sync: Checked 66 packages
- ok ruff check: All checks passed!
- ok ruff format --check: 1022 files already formatted
- ok mypy: Success: no issues found in 160 source files
- ok pytest --cov: 6002 passed; TOTAL 7710 statements, 0 missed, 2044 branches, 0 partial, 100%
- ok traceability: every checked spec scenario has a Gherkin scenario
- ok openspec validate: 16 passed, 0 failed

7 of 7 gates passed.

QA:
- Scripted pass (qa-start): 218 of 220 selected, 218 passed, 0 known, 0 failed, 0 fixed?.
- Pack (qa-end and fixes): 225 passed, 0 known, 0 failed, 0 fixed?, 116-117 s.
- Defect check: 0 open, 0 blocking.

Mutations (D3): 14 run, 14 killed.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 4 | 4 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 1 | 1 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 2 observations | 0 | 0 | 0 | 2 |
| general-purpose (mutation run) | sonnet / medium | 0 (14 of 14 caught) | 0 | 0 | 0 | 0 |

## Findings

- F-01 spec-reviewer | minor | auto-fix: "a due time followed by other words" did not say what `<words>` is. Both new requirements now use task-capture's wording, the longest leading run that reads as a due time.
- F-02 spec-reviewer | minor | auto-fix: "every ID as a number as given" read two ways. It now says "as a number without `#` or leading zeros, in the order given, repeats included".
- F-03 spec-reviewer | minor | auto-fix: no scenario for a task in the bin past its due time. Added "A task in the bin past its due time is not shown overdue", confirmed in `src/tq/render/table.py` `_state_cell`, with mutation 6 caught.
- F-04 spec-reviewer | minor | auto-fix: task-show's Purpose did not name the unknown-ID error with `--due`, or showing without a writer. A delta cannot carry a Purpose, so the Lead edits it at archive (task 3.5).
- F-01 code-reviewer | minor | auto-fix: the widened 4400-digit WHEN built its argv with three unpacked conditionals. The test engineer rewrote it as plain statements with `shlex.split`, and `--yes` is now accepted only after a command. Round 2 found nothing new. The proof is the gate run: the refactor adds no assertion, and each THEN a mutation trips is unchanged.
- QA observation 1 | dismissed: the due error quotes the whole run as unrecognized before naming the part that reads. `add` prints the same wording under due-expressions, so it is not a defect.
- QA observation 2 | dismissed, wrong on inspection: task-list's "Show the bin" already says the bin view shows the removal time.
- Lead | minor | auto-fix: the drafter dropped rescheduling's clause "The priority, title and other times stay as they were" to fit `--strict`'s 500 characters. The Lead restored it, then split the no-title-advice sentence into its own ADDED requirement in dup and in rescheduling to stay under the limit.
- process | minor | backlog B-171: `flow.py red` needs at least one positional id, so a change whose tests all pass by design cannot run it. The Lead ran the fingerprint checks and the 18 tests by hand instead (18 passed, both fingerprints unchanged).
- process | minor: the QA engineer's R-62 heading again broke the run-log check (a free-text `commit:` field). This is B-160's trigger, the fourth time; the item is already planned in this wave. The Lead set the field to `working-tree`.
- process | minor: one test-engineer run (group 2, purge) ended without a work record.
- process | minor: the Lead wrote this report's sections itself, not through a drafter run. The content was all in hand, so one call replaced a snapshot, a run and a diff read.
- Watchdog: it ran for every unattended stretch. No notice failed.
- Reinstalls: none.

## Maker edits to watched paths

None. The report task's two watched-paths steps listed no changed and no new files.

## Decisions for you

None.

## Team cost

Agents, change close-spec-review-findings-4 (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 707,523 | 0.89 | 0.44 |
| drafter | claude-sonnet-5-5 | medium | 1 | 3,839,190 | 1.21 | 1.21 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 462,424 | 0.24 | 0.24 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 2,705,221 | 0.25 | 0.25 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 405,490 | 0.58 | 0.58 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 957,119 | 0.53 | 0.18 |

Total: $3.70 over 9 runs. The Lead's session cost $5.86, and its first call carried 46,405 tokens of context.

Change KPIs:
- Turnaround: 18 min from G1, estimate 10-25: met
- Cost per change: $9.56 (agents $3.70, Lead session $5.86), estimate $7-12: met
- Escaped defects: counted at retros, once found
- QA pack time: 116 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 4.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 61%: not met (≤ 50%; ≤ 40% for product and other changes once B-162 splits it). Cause: the agents' runs were small ($3.70 over 9 runs). Meanwhile the Lead ran the INTAKE probes, restructured the delta specs after the spec review (its F-01 pushed two requirements past 500 characters), and triaged three review rounds.
- Time-box overruns: 0%, 0 of 9 runs: met (≤ 10%)

Work per backlog item: every run served B-169. The work-records footer counts 1 run without a record: test-engineer group 2 (under Findings).

Estimate against actuals:
- Size: medium (estimated medium).
- Cost: $9.56, inside $7-12.
- Time: 18 min from G1 to G2, inside 10-25.

## Tier changes

None.

Reply "accept", or say what to change.
