# Acceptance: speed-up-test-suite

## Outcome

The gate's test run now uses every CPU: `pytest --cov` takes about 15 s instead of 66.7 s
(3703 tests, still 100% branch coverage of `src/` and `scripts/`). Every gate run is still
a full run; new fitness tests refuse a gate argv that drops `--cov` or narrows the run in
any spelling, and workers in `addopts`. Slow real waits are shorter, three script test
files call `main(argv)` in-process, and the small cuts of the 2026-11-28 review are made,
each proven by its mutation. The area test sets the user asked for are parked as B-98
behind ADR-26's measured trigger (30 s). QA verified D-13 (B-97).

## Demo

```
$ uv run python scripts/run_gates.py      # before (2026-11-30, HEAD c56b9fa)
ok    pytest --cov           66.7s  3691 passed in 66.07s (0:01:06) | TOTAL 3939 0 948 0 100%
$ uv run python scripts/run_gates.py      # after
ok    pytest --cov           15.0s  3703 passed in 14.55s | TOTAL 3939 0 948 0 100%
```

Distribution mode, three runs each of the gate's pytest line: `--dist load` 18.5, 17.8,
17.8 s; `--dist loadfile` 14.6, 15.0, 15.3 s (adopted). Gate command after BUILD, three runs
in a row: 15.2, 14.6, 15.1 s, all 7 gates passing each time (RK-17).

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.16ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.0s  521 files already formatted
ok    mypy                    0.2s  Success: no issues found in 94 source files
ok    pytest --cov           15.0s  3703 passed in 14.55s | TOTAL 3939 0 948 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 11 passed, 0 failed (11 items)
7 of 7 gates passed.
```

QA: the `fixes` task's scripted pass, 147 scenarios: 147 passed, 0 known, 0 failed;
`--check-defects`: 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 3 (1 major, 2 minor) | 1 (F-01) | 1 (F-02, merged into B-98) | 0 | 0 (F-03: Lead's decision, below) |
| code-reviewer (2 runs) | opus / high | 11 (1 major, 10 minor) | 11 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 7 (7 minor) | 7 | 0 | 0 | 0 |
| ux-reviewer | opus / medium | 2 (2 minor) | 2 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 4 observations; D-13 verified | 0 | 0 | 0 | 4 observations, no action |

## Findings

- architect F-01 fitness-gap major: nothing checked the gate's own argv. Fixed: fitness
  tests in `test_coverage_gate.py` (D2), later an allow-list (code review F-08).
- architect F-02 cohesion minor: product tests import `qa_lib.old_database`. Backlog:
  merged into B-98 (it matters only once sets exist).
- architect F-03 undocumented-decision minor: no quality scenario states gate turnaround.
  Lead's decision (below): no new driver; the 30 s trigger lives in ADR-26.
- code review F-01 contract-drift major: RK-17 and RK-08's mitigation not written though
  task 4.1 was ticked. Fixed: both written.
- code review F-02 test-weakness minor: joined and configuration spellings escaped the
  checker. Fixed; mutations `--override-ini=testpaths=tests/unit`, `-kgate`, `-nauto` caught.
- code review F-03 error-path minor: the guard's deny reason and the profile's gate line.
  Fixed: exact `--dist=loadfile` allowed, reason names both options.
- code review F-04 rule-violation minor: three shortened waits still machine-speed bound.
  Fixed: explore timeout 1 s, scenario locks 0.5 s, sandbox lock 0.3 s.
- code review F-05 rule-violation minor (= prompt audit F-04): the new script rule
  contradicted the kept hook tests. Fixed: reworded.
- code review F-06 readability minor: fixture parameter and `int(str(...))`. Fixed.
- code review F-07 contract-drift minor: 17 s figure and the plan row. Fixed.
- code review F-08 test-weakness minor (round 2): stacked short flags escaped. Fixed: the
  gate argv check is an allow-list; mutations `-xkgate` and addopts `-qn4` caught.
- code review F-09 contract-drift minor (round 2): design not revised for F-02, F-04, F-05.
  Fixed: "Revised in VERIFY" notes.
- code review F-10 contract-drift minor (round 2): RK-17 cited a missing rule. Fixed: the
  rule is in `testing.md`.
- code review F-11 simplification minor (round 2): two loops with one body. Fixed (gone
  with the allow-list).
- prompt audit F-01 contradiction minor: the profile's gate line was denied by the guard.
  Fixed (with code review F-03).
- prompt audit F-02, F-03 minor: the wave-4 authorization's report section and its relation
  to the lifecycle's stops. Fixed: roster reworded.
- prompt audit F-05 duplicate-drift minor: the makers' option lists. Fixed.
- prompt audit F-06 contradiction minor: L-51's roster line was `adapter`. Fixed: `core`.
- prompt audit F-01 (round 2) ambiguous-instruction minor: an escalation before G2 has no
  report. Fixed: roster reworded.
- UX F-01, F-02 consistency minor: README's gate table. Fixed: the runner as a sentence,
  `--no-cache`, `openspec validate` added.
- Mutation run by the Lead, dismissed: `scripts/qa_lib/process.py:59` `holder.join()` ->
  `pass` survives every test: an equivalent mutation (the holder thread has already failed
  and ends at once); the cuts file named only line 64, which is caught. 33 other mutations
  caught.
- QA observations, no action: D-13's "at once" is shown by output, not timed (its
  automated tests cover it); the known tag on QA-149 came off at fix time, before QA ran it
  (harmless); QA does not check the gate line; the write-ahead-log newer database is not
  reachable by the runner (B-92 covers runner directives).
- Process finding, minor: the Lead's mutation tool first reported two false survivors
  (stale bytecode from same-size edits in the same second); fixed in the scratch tool with
  `PYTHONDONTWRITEBYTECODE=1` and every mutation rerun.
- Process: no run passed its time box.

## Maker edits to watched paths

Changed (all tests, by the test engineer, each named in the tasks or a finding):
`tests/unit/test_claude_guard.py`, `tests/unit/test_coverage_gate.py`,
`tests/unit/test_guard_makers.py`, `tests/unit/test_lane_fingerprint.py`,
`tests/unit/test_review_diff.py`, `tests/unit/test_run_gates.py`. New: none. The guard and
gate scripts (`scripts/run_gates.py`, `scripts/guard_makers.py`) were changed by the Lead.

## Decisions for you

None.

## Decisions made for you

Taken under the wave-4 authorization (L-51), each reversible:

- **Area test sets deferred (B-78, ADR-26).** You asked for test sets per area and left
  the coverage question to the architect. The architect recommended workers now and the
  sets later. I took that: the gate went from 66.7 s to 15 s, and sets would have saved at
  most one of two full runs per task group while moving about 40 test files. The sets are
  parked as B-98, back when the gate's pytest line passes 30 s (median of 3) or a time box
  overruns on the gate.
- **ADR-26 accepted, RK-17 added, RK-08's mitigation changed.** As drafted, with the
  measured `--dist=loadfile` added to ADR-26.
- **No new quality driver (architect F-03).** Adding "fast feedback for the team" (QS-09)
  would change the drivers, which is yours to decide; the 30 s trigger lives in ADR-26
  instead. Say so if you want QS-09.
- **`--dist=loadfile`** instead of the design's `loadgroup` trial: no code needed, 2.8 s
  faster than `load`.

## Team cost

Agents, change speed-up-test-suite:

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,886,222 | 1.91 | 0.96 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,057,998 | 1.05 | 0.52 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 3,260,127 | 0.06 | 0.06 |
| solution-architect | claude-opus-5-5 | medium | 1 | 850,039 | 1.09 | 1.09 |
| test-engineer | claude-sonnet-5-5 | low | 6 | 2,548,747 | 1.55 | 0.26 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 141,896 | 0.23 | 0.23 |

Total 5.88 over 13 runs. Lead session so far: 7.43 (first call 44,395 tokens of context);
this session will run the whole of wave 4, so its total is shared by the four changes and
this figure covers INTAKE to G2 of this one.

Work per item: B-78 architect 1 run, code reviewer 2, prompt auditor 2, test engineer 4,
UX 1; B-79 test engineer 3; B-80 test engineer 2; B-81 test engineer 2; B-97 QA 1. Every
run has a work record.

Estimate against actuals: size large (as estimated); cost about $13.31 (agents 5.88 + Lead
7.43) against $26-46, below the range; time about 46 min from G1 to G2 against 40-90,
inside.

## Tier changes

None.

Accepted by the Lead under L-51.
