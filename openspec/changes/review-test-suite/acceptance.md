# Acceptance: review-test-suite

## Outcome

The test suite and the test engineer's work have been measured and reviewed, and the results
are saved in `docs/reviews/test-suite/2026-11-28.md`. It holds the measurements, 48 findings
from five review runs and ten ranked proposals. Its appendix, `2026-11-28-cuts.md`, gives
each cut's remaining test and mutations. Nothing in `tq`, its tests or its specs changed.
The headlines:

- **Test engineer.** It costs about $1.94 per change. Better briefs (P1) and smaller task
  groups (P3) would save about $0.60 of that. A layer rule that stops writing the same check
  in three layers (P2) would save $0.10-0.40 more.
- **Gate time.** The gate's pytest run takes 51.6 s on one of 16 CPUs. Shorter real waits
  and testing scripts in-process (P6 to P8) would take off about 16 s, and the end-to-end
  cuts (P2) about 4 s more. Parallel workers (P5) would bring it to roughly 10-20 s.
- **Test count.** About 250 of the 3,496 tests (7%) can go without losing a check: 72
  duplicated end-to-end tests and 159 duplicated guard cases among them.
- **Two real gaps.** Two tests are missing:
  - the QA sandbox's refusal of `XDG_CONFIG_HOME` and `XDG_CACHE_HOME` has no test (A-F09);
  - `--due today` before 09:00 is tested only on gate runs made before 09:00 UTC (C-F05).

## Demo

No behavior of `tq` changed, so there is nothing to run against a data directory. These are
the change's records:

```
$ ls docs/reviews/test-suite/
2026-11-28-cuts.md  2026-11-28.md
$ grep -c '^| P[0-9]' docs/reviews/test-suite/2026-11-28.md
10
$ uv run pytest -q tests/unit/test_structure_map.py tests/unit/test_plan.py
41 passed
```

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.15ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  453 files already formatted
ok    mypy                    0.2s  Success: no issues found in 88 source files
ok    pytest --cov           52.3s  3496 passed in 51.67s | TOTAL 3814 0 992 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

The QA confirmation run (R-20):

- the scripted pass: 3 of 3 smoke scenarios passed;
- the full pack after exploration: 93 scenarios, 92 passed, 1 known (QA-085, D-11), 0 failed;
- `--check-defects`: 1 open, 0 blocking;
- no new defect.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer, area A (QA runner, workflow and gates) | opus / high | 12 (1 major) | 0 | 11 proposals | 1 (A-F09, Q1) | 0 |
| code-reviewer, area B (guards) | opus / high | 14 | 0 | 13 proposals | 1 (B-F03, Q5) | 0 |
| code-reviewer, area C (end-to-end and behavior) | opus / high | 9 (1 major) | 0 | 7 proposals | 2 (C-F03 Q3, C-F05 Q1) | 0 |
| solution-architect audit, scoped to the tests (1 run) | opus / medium | 7 (2 major) | 0 | 5 proposals | 2 (AR-F03 Q4, AR-F07 Q6) | 0 |
| transcript reviewer (general-purpose, not on the roster) | opus / medium | 6 (2 major) | 0 | 6 proposals | 1, part of TE-F04 (Q2) | 0 |
| code-reviewer, the change's diff (round 1) | opus / high | 11 (2 major) | 11 | 0 | 0 | 0 |
| code-reviewer, rerun (round 2) | opus / high | 10 (1 major) | 9 | 0 | 1 (its F-01) | 0 |
| qa-engineer | haiku / high | 0 (2 observations) | 0 | 0 | 0 | 1 observation |

The review runs' 48 findings are proposals for later changes, so none was fixed here. "Backlog"
counts those the user's "accept" turns into backlog items (design D7).

## Findings

The 48 review findings are in the report (`docs/reviews/test-suite/2026-11-28.md`, Findings),
each with its class. The findings on this change's own records:

Round 1, code reviewer (all fixed):

- F-01 contract-drift, major: the report lacked D1 point 4's remaining test and mutation per
  cut. Fixed: the appendix `2026-11-28-cuts.md`, plus Invariants kept and Risk columns.
- F-02 contract-drift, major: P2 dropped C-F05's prerequisite. Fixed: its After column.
- F-03 to F-05 correctness, minor: test totals, the M2 row count, the subset share, the top-20
  count, the times and the runs per change. Fixed.
- F-06 contract-drift, minor: the M3, M4, M2-slowest and M5 tables were missing; the gate-use
  count was not measured. Fixed: the tables added, and D2 records the stand-in.
- F-07 correctness, minor: the proposals were not in their stated order. Fixed: reordered and
  renumbered.
- F-08 contract-drift, minor: P5 did not name `pyproject.toml`, `uv.lock` or the timing
  bounds. Fixed.
- F-09 and F-10 readability, minor: Q1 to Q6 were undefined, and the runs list was split.
  Fixed.
- F-11 rule-violation, minor: the `PLAN.md` "Last updated" line was stale. Fixed.

Round 2, code reviewer (minors fixed; the major goes to you as it is, by the lifecycle's
second-round rule):

- F-01 contract-drift, **major**: the rewrite dropped the proposals' "Fits" column, so no
  proposal names its planned change (D6 item 3). Under Decisions for you.
- F-02 to F-05, F-09 minor: the slowest-tests sentence; the B-F08 and B-F09 row counts
  (rows are now listed by content); a C-F08 mutation that aimed at a test the same proposal
  cuts; an appendix fitness test missing from P4; mutations without file and line. Fixed.
- F-06 to F-08 minor: P5's After cell, P7's invariants, and Q1 not saying that fixing now
  amends the change. Fixed.
- F-10 docs-sync, minor: the proposal and the design did not list the appendix. Fixed.

Dismissed:

- QA observation 1: the `--due` error quotes every word after `--due`. Dismissed: it matches
  the README's rule that `--due` reads all the words after it, and QA judged it clear.

Process (minor):

- **Overrun.** The area-B code reviewer took 13.5 min against its 10 min time box. Cause: no
  hung command or waiting question; it read all six guard scripts and the timing data for a
  1,637-line area. A box of about 15 min fits a whole-area review.
- **The Lead's error.** The measurement header I handed the reviewers said that end-to-end
  coverage runs in subprocesses. ADR-18 says end-to-end runs are not measured. Area C's
  reviewer corrected it, and the report states it rightly.

## Maker edits to watched paths

None: the change ran no maker, and the `report` task's two watched-paths steps listed nothing.

## Decisions for you

1. **The proposals.** I recommend accepting P1 to P10 as one backlog item each (B-74 to
   B-83), with estimates, placed as four changes in wave 2 before split-due-expressions, in
   this order, because it follows your order of cost first:
   - **tune-test-engineer-briefs** (P1, P3): the test engineer's agent file and the
     lifecycle's BUILD briefs and grouping. Medium, $8-15, 20-45 min. It is first because
     it saves the most dollars and only edits instruction files.
   - **slim-test-layers** (P2, P9, P10): the layer rule in `testing.md`, the 72 end-to-end
     cuts, the guard-table trims and the weak tests. Large, $18-32, 25-60 min.
   - **speed-up-test-suite** (P5 to P8): the shorter waits, scripts tested in-process, the
     small cuts, then `/architect decide` on pytest-xdist and its adoption. Large, $20-35,
     30-70 min.
   - **tidy-structure-and-tests** (row 11) gains P4, the shared test support and the git
     isolation. Re-estimated $22-38, 25-60 min.
2. **Round-2 F-01 (major): restore the "Fits" column.** I recommend restoring it at CLOSE with
   the grouping of decision 1, because D6 requires it and the plan reads it.
3. **Q1: the two major gaps** (A-F09 sandbox variables, C-F05 `today` before 09:00). I
   recommend fixing both now, before CLOSE:
   - Why: A-F09 guards your real configuration, and P2 cannot cut its end-to-end test until
     C-F05 is fixed.
   - Cost: one test-engineer run (two cases in two test files, which pass on today's code
     and are proven red by a mutation), about $0.50 and 10 minutes.
   - It amends this change's proposal and design D8, which said no test changes.
4. **Q2: allow `git ls-files` and `pytest --collect-only` in the maker guard.** I recommend
   not now. P1 gives the agent the working replacements first; widening a security guard
   for about $0.05 per change is not worth it while P1 may remove the need. This would
   become a backlog item, triggered by more than one denied call per run after P1.
5. **Q3: the real 5 s timeout test.** I recommend keeping it and shortening it to about 5.2 s
   (C-F02), not dropping it (C-F03). The spec states the five seconds, the test support
   records the intent to keep the real wait end-to-end, and with P5 its cost hides behind
   parallel workers.
6. **Q4: the tooling tests.** I recommend keeping one full gate, as AR-F03 does: running the
   tooling tests only when `scripts/` changes would skip tests that check product files, and
   would bring back the second coverage floor ADR-18 rejected.
7. **Q5: B-F03, the protected-script cases (52 tests).** I recommend declining it. The
   guards are security boundaries, the 52 tests take about 0.05 s, and the hand-kept lists
   catch a script dropped from both the profile and the tuple.
8. **Q6: RK-08.** I recommend adding this entry to the risk register:

   ```
   ## RK-08 Gate time grows with every change
   - status: open
   - likelihood: high
   - impact: medium
   - since: 2026-11-28, review-test-suite
   - statement: If each change keeps adding about 200 tests and 3 s to a serial suite, then the gate passes 90 s within about a dozen changes, and makers and the Lead overrun their time boxes, for the lifecycle's turnaround.
   - mitigation: reduce: parallel workers (P5), lowest-layer assignment (P2), scripts tested in-process (P7)
   - owner: solution architect
   - review: when the gate's pytest line exceeds 60 s, or a maker run overruns on the gate
   - links: ADR-18, B-67
   ```

No ADR is proposed by this change. P5's ADR is drafted in speed-up-test-suite.

## Team cost

```
Agent cost, change review-test-suite (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 5 | 11,233,468 | 10.13 | 2.03 |
| general-purpose | claude-opus-5-5 | medium | 1 | 936,589 | 1.00 | 1.00 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 681,456 | 0.02 | 0.02 |
| solution-architect | claude-opus-5-5 | medium | 1 | 1,075,786 | 1.02 | 1.02 |

Total 12.17 over 8 runs

Lead session 810dbb5f: 6.88 (opus / high; 14,120,328 tokens). First call: 44,023 tokens of context.
```

```
Agent work, change review-test-suite

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-67 | code-reviewer | 5 | 10.13 | - | 56 (5 major, 51 minor) | 0 |
| B-67 | general-purpose | 1 | 1.00 | - | 6 (2 major, 4 minor) | 0 |
| B-67 | qa-engineer | 1 | 0.02 | - | - | 2 |
| B-67 | solution-architect | 1 | 1.02 | - | 7 (2 major, 5 minor) | 0 |
```

Every run has a work record. The Lead session covers only this change. Its first call, 44,023
tokens, is under the 50,000 mark.

Estimate against actuals:

| | Estimate | Actual | |
|---|---|---|---|
| Size | medium | medium (3 task groups, 9 files) | inside |
| Cost | $12-24 | $19.05 ($12.17 agents + $6.88 Lead) | inside |
| Time, G1 to G2 | 30-60 min | about 35 min | inside |

The code reviews of whole areas cost about $2.03 a run, against the $1.07 average for a
change's diff.

## After G2

The user answered "accept", which takes every recommendation above. Before CLOSE:

- **Decision 3 (Q1).** Task group 4 was added (design D8, amended) and one test-engineer run
  (sonnet / low, 13 s, 7 tool calls) added three cases:
  - `test_sandbox.py::test_build_env_refuses_a_variable_that_isolates_the_sandbox[XDG_CONFIG_HOME]`
    and `[XDG_CACHE_HOME]`;
  - `test_parse_due.py::test_accepted_forms_from_a_tuesday_morning[today-expected27]`.
- **Red and gates.** The `red` task passed them as `--passing` (they close coverage gaps). The
  Lead proved each red by its mutation, then restored the code:
  - dropping `"XDG_CONFIG_HOME"`, then `"XDG_CACHE_HOME"`, from `FORBIDDEN_ENV` failed the
    matching case;
  - dropping `and moment <= local_now` in `resolve.py` failed the `today` case.

  The `green` task passed all 7 gates: pytest 3,499 passed, 100% branch coverage.
- **Decision 2.** The Fits column is restored, and the report's Decisions are filled in.
- **Decision 8 (Q6).** RK-08 is in the register.
- **Decision 1.** B-74 to B-83 are in the backlog.
- **Decision 4 (Q2).** B-84 is in the backlog: the user said "not now" to the guard allowance.

## Tier changes

None. This change ran no test engineer, so its sonnet / low trial (1 of 2 changes done)
carries on to the next change that runs it.

Reply "accept", or say what to change.
