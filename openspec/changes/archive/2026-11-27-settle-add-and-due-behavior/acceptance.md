# Acceptance: settle-add-and-due-behavior

## Outcome

`add` and `when` now behave as specified in every corner QA and the whole-spec review found.
- **Due times:**
  - `5 pm` and `5:30 pm` work.
  - `-1h` gets the normal "unrecognized due time" error.
  - A date on or after 31 Dec 9999 says "too far in the future", and a year-1 date says "in the past".
  - A daylight-saving gap moves forward.
  - A repeated `--due` or `-p` keeps the last value.
- **Titles:**
  - Tabs and control characters become spaces.
  - `-5 degrees` is a title.
  - `-x`, `-pizza`, `-plow` and `-hot` need `--`, and the error says so.
- **Command line:**
  - `tq` alone prints the help (exit 2), and `tq --version` prints `tq 0.1.0`.
  - Abbreviated options are refused.
  - An ID of thousands of digits gets "There is no task #N.".
- **Failures:**
  - An unknown `TZ` gets one warning and the command goes on in UTC.
  - `add` reports a typo before it opens the database.
  - `add` with a closed output is specified.
- **Hints (ADR-16):** command-line hints live in `cli`/`render`, and `when` no longer gets `add`'s title advice. A fitness test keeps commands and options out of the inner layers.
- **Records:** a closed backlog item, defect or risk now names the commits that closed it (L-30, your rule). The format tests require it for everything closed from now on.

## Demo

Run against a throwaway data directory on Friday 27 Nov 2026, 17:45 EET:

```
$ tq --version
tq 0.1.0
$ tq add call dentist --due fri 5 pm -p high
added #1  call dentist  [high]  (due Fri 4 Dec 17:00)
$ tq when tomorrow 9am call
tq: Unrecognized due time 'tomorrow 9am call'. Use YYYY-MM-DD HH:MM (...), or HH:MM. Only 'tomorrow 9am' reads as a due time.
[exit 1]
$ tq add far --due 9999-12-31 23:59
tq: '9999-12-31 23:59' is too far in the future; tq accepts due times before 31 Dec 9999.
[exit 1]
$ tq add -pizza night
usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
tq add: error: unrecognized arguments: -pizza
tq add: if '-pizza' is part of the title, write -- before the title words.
[exit 2]
$ tq add -- -pizza night
added #2  -pizza night
$ tq list --don
usage: tq list [-h] [--done | --bin]
tq list: error: unrecognized arguments: --don
[exit 2]
$ TZ=Nowhere/Land tq list
tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.
#1  high  Fri 4 Dec 15:00  call dentist
#2  -     -                -pizza night
```

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.16ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.0s  368 files already formatted
ok    mypy                    0.1s  Success: no issues found in 72 source files
ok    pytest --cov           41.5s  2514 passed in 40.97s | TOTAL 2970 0 768 0 100%
ok    traceability            0.0s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 8 passed, 0 failed (8 items)
7 of 7 gates passed.
```

- QA: `qa_run.py --all` gives 75 scenarios, 75 passed. `--check-defects` gives 0 open, 0 blocking.
- D-04, D-05, D-06 and D-10 are `verified`.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (change deltas) | opus / medium | 14 | 12 | 1 | 0 | 1 |
| code-reviewer (2 runs) | opus / high | 18 | 9 | 8 | 1 | 0 |
| solution-architect review (2 runs) | opus / medium | 5 | 2 | 2 | 1 | 0 |
| ux-reviewer (2 runs) | opus / medium | 6 | 2 | 4 | 0 | 0 |
| prompt audit (general-purpose, 2 runs) | opus / high | 11 | 11 | 0 | 0 | 0 |
| qa-engineer | sonnet / medium | 0 defects, 5 observations | – | 5 | 0 | 0 |
| software-engineer disputes | sonnet / medium | 3 | 3 (upheld, tests fixed) | 0 | 0 | 0 |
| test-engineer doubts | sonnet / medium | 2 | 1 | 0 | 0 | 1 |

## Findings

**Spec review of the deltas** (2026-11-27):
- Fixed in the deltas: F-01 (major, D-10 scenarios), F-02, F-03, F-04, F-06, F-07, F-08, F-09, F-10, F-11, F-12.
- At archive (task 6.7): F-05.
- Backlog: F-14 is B-58.
- Dismissed: F-13. Both descriptions fit the one message.

**Code review, first run:**
- F-01 major, a year-1 date called "too far": auto-fixed.
- F-02 major, a version lookup on every command: auto-fixed, with a start-up fitness test.
- F-03 major, `-pizza` read as `-p izza`: escalated, and you chose "refuse, with the hint"; fixed.
- F-04 major, `digits.py` untested: auto-fixed. The mutation survived 2412 tests, and 16 tests now catch it.
- F-05, the fitness checker missed a literal `tq restore`: auto-fixed. The mutation survived, and 4 tests now catch it.
- F-06, F-08, F-09, F-10: auto-fixed.
- F-07, `add_task` has no `src` caller: backlog B-62.

**Code review, rerun** (second round, sent to G2 as it is):
- F-01, F-02, F-04, F-07, F-08: backlog B-63.
- F-03: B-61.
- F-05 and F-06: already fixed by the prompt-audit round.

**Architecture review:**
- F-01 (start-up cost) and F-03 (checker gaps): auto-fixed.
- F-02, `cli/time_zone.py` reads zone files although ADR-04 says only `storage` touches the disk: escalated (Decisions).
- F-04: backlog B-62.
- Rerun F-01, argument reading split between `parsers.py` and `capture.py`: backlog B-61.
- Register proposals: Decisions.

**UX review:**
- F-01 major, the year-1 message: auto-fixed.
- F-02, F-03, F-04 (restore-hint full stop, `add`'s example, "unknown command" for an option): backlog B-61. ADR-16 rule 5 keeps wording changes out of a move.
- Rerun F-01 (a "write -p high" hint): B-61.
- Rerun F-02: the README dash rule, auto-fixed.

**Prompt audit:**
- First run: F-01 major (`commits` optional), F-02 major (no rule for no-commit cases), F-03..F-06. All auto-fixed: required with exempt sets, full hashes, no-work phrases, step 5, L-30 measures.
- Rerun: F-01 major (dropped items unchecked) and F-02..F-05, all auto-fixed. The test engineer fixed F-01, and its mutation is caught.

**QA R-12:**
- No defect.
- Five observations: `-p=high` (since refused), `--version x`, the terse `13 pm` error, empty `TZ`, and the `! ` trailing space in the QA format. They went to B-61 and B-20.

**Makers:**
- Software-engineer disputes: three, all upheld. These were `test_cli.py` (`when` vs `add` text), the `program_help` step overwriting the exit code, and the old tab case in `test_task.py`.
- Test-engineer doubts:
  - F-01: where `DueTooFarError` lives. Fixed in the design.
  - F-02: dismissed. `normalize` cannot tell `dec 5 pm` from a time, and the contract is tested through `parse_due`.
- Test weakness in group 5: two mutations of the hash check survived. Fixed, and both are now caught.

**Process findings (the Lead's):**
- (minor) A mutation restore within the same second left stale bytecode. The 9999-limit mutation (`31`→`30`, same size) kept running after the restore, and a correct build looked like a bug for one loop. The `mutation-spot-check` skill already says to delete bytecode before and after; my scripts skipped it until then.
- (minor) B-36's trigger fired with this change (it edits the defect format and `test_qa_files.py`), and I missed it at PROPOSE. It is planned into the first tooling change.

## Maker edits to watched paths

```
 tests/unit/test_arch_docs.py          | 120 ++++++++++++++++-
 tests/unit/test_architecture_rules.py | 233 ++++++++++++++++++++++++++++++++++
 tests/unit/test_backlog.py            | 166 ++++++++++++++++++++++--
 tests/unit/test_qa_files.py           | 164 ++++++++++++++++++++++--
```

All four are test-engineer edits, and every one was asked for:
- `test_architecture_rules.py`: the ADR-16 string fitness test (B-21), the start-up import probe (architecture F-01), and the checker's literal-command and bare-`--` branches.
- The three format tests: the `commits` rule (L-30).

No gate was loosened. The only loosening of an existing check: abbreviated `commits` hashes were accepted at first and are now refused.

## Decisions for you

1. **Clarify ADR-04's disk rule** (architecture F-02). I recommend accepting: amend ADR-04's Consequences and `.claude/rules/architecture.md` to "`storage` is the only layer that reads or writes the task data and the data directory; `cli` may read process configuration (environment variables, the system time-zone database) to report on it". The new TZ check reads zone files, and B-59's config file will need the same allowance. It clarifies the decision's intent rather than reversing it.
2. **Risk register.** I recommend accepting all three, because they follow the reviews' evidence:
   - RK-01: the review trigger becomes "when B-07 or ADR-14 is taken up, or a change adds work before command dispatch", linked to the start-up import fitness test.
   - RK-03: add QS-04 to its links.
   - RK-04 (new), "Dash-digit due values rely on a private argparse attribute": accepted, likelihood low, impact medium. A Python upgrade that changes `_negative_number_matcher` would bring D-05 back. `tests/unit/test_cli_dash_words.py` fails first, and the fallback is a pre-pass in `cli/parsers.py`.
3. **Backlog grooming** (your request). At CLOSE I'll apply the closes and merges from my grooming message as a separate commit after the archive:
   - drop B-04;
   - merge B-02/55/58 into B-01, B-53/54/57 into B-52, B-35/32/56/50 into B-20, B-08/09/13 into B-11, and B-47/42/51/14 into B-46;
   - the attack plan: three tooling changes, then retro R-03 and the optimization change, then two spec-gap changes, then features.
4. **Agent localization** (your request). At CLOSE I'll record L-31 as a trial: every brief names the relevant and the irrelevant areas, and the test engineer's brief also names each capability's feature file and step module. The four reruns that had these hints used 2–10 tool calls each. The lifecycle wording goes into `improve-review-tooling`.
5. **Whole-spec review.** I recommend marking it done (`spec_review_candidates.py --mark`); its 15 findings are folded into this change or in the backlog (B-52..B-57, B-01).

## Team cost

Agents, `report --change settle-add-and-due-behavior` (after `harvest`):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 4,239,609 | 3.30 | 1.65 |
| general-purpose (prompt audit) | claude-opus-5-5 | high | 2 | 1,107,336 | 1.40 | 0.70 |
| qa-engineer | claude-sonnet-5-5 | medium | 1 | 2,471,296 | 0.70 | 0.70 |
| software-engineer | claude-sonnet-5-5 | medium | 5 | 4,345,158 | 1.67 | 0.33 |
| solution-architect | claude-opus-5-5 | medium | 2 | 1,493,615 | 1.48 | 0.74 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 618,847 | 0.92 | 0.92 |
| test-engineer | claude-sonnet-5-5 | medium | 7 | 23,714,990 | 5.97 | 0.85 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 908,753 | 1.15 | 0.58 |

Total 16.57 over 22 runs.

- **Lead,** `report --run c52aab71-7d2a-43fd-bd7d-17600213ee9a`: one session, $17.35, 51.4M tokens. The first call had 43,213 tokens of context, under the 50,000 threshold.
- **The Lead session also carried non-change work:** the whole-spec review (its agent run is `[adhoc]` and not in the table above), the backlog grooming and the localization analysis.

Work per backlog item, `work --change`:
- Every run has a work record; no run is missing one.
- B-21 drew the most: test engineer 4 runs at $5.18, software engineer 5 runs at $1.67.
- The group 5 `commits` runs are "no item" (3 test-engineer runs, $0.79), as is the prompt audit (2 runs, $1.40).

Estimate against actuals:

| | Estimate | Actual | Inside? |
|---|---|---|---|
| Size | large | large (5 groups + a VERIFY fix round, 88 files changed or added, the change folder and `qa/` included) | yes |
| Cost | $16–27 | $33.92 ($16.57 agents + $17.35 Lead) | **no**, $6.92 over |
| Time, G1 to G2 | 60–120 min | 16:43 → 17:50, 67 min | yes |

The driver of the miss is the test engineer: 7 runs and 23.7M tokens ($5.97). Three of those runs came from scope added after G1: the `commits` rule (group 5) and the two VERIFY fix rounds. The Lead's share is overstated by the adhoc review, the grooming and the analysis, which belong to no change.

## Tier changes

None.

Reply "accept", or say what to change.
