# Acceptance: slim-test-layers

## Outcome

Each check now lives at the lowest layer that can make it, and `.claude/rules/testing.md`
says so: an end-to-end test checks only what the installed process adds (real standard
input and clock, the real environment, processes at once, exit statuses and streams through
a shell, the installed entry point). The suite went from 3703 to 3435 tests (-268) with
coverage still 100%:

- the end-to-end duplicates of behavior scenarios are gone (the whole flexible-due file,
  most of add, priority, list, done/rm and failures);
- `tests/unit/test_cli.py` lost its one-for-one copies of scenarios;
- the guard tables lost their repeated rows;
- weak guard and sandbox tests can now fail;
- the end-to-end helpers live in one module, `tests/support/e2e_helpers.py`, and a "nothing
  stored" check can no longer pass on a wrong file name.

QA added two scenarios for overdue marking on the real clock and the list's tie order.

## Demo

```
$ uv run python scripts/run_gates.py     # before (after speed-up-test-suite)
ok    pytest --cov           15.0s  3703 passed in 14.55s | TOTAL 3939 0 948 0 100%
$ uv run python scripts/run_gates.py     # after
ok    pytest --cov           14.2s  3435 passed in 13.74s | TOTAL 3939 0 948 0 100%
$ ls tests/e2e
conftest.py  test_add_e2e.py  test_command_line_e2e.py  test_done_rm_e2e.py
test_failures_e2e.py  test_list_e2e.py  test_priority_e2e.py  test_purge_e2e.py  test_watch_e2e.py
```

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.20ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.0s  526 files already formatted
ok    mypy                    0.1s  Success: no issues found in 94 source files
ok    pytest --cov           14.2s  3435 passed in 13.74s | TOTAL 3939 0 948 0 100%
ok    traceability            0.0s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.5s  Totals: 11 passed, 0 failed (11 items)
7 of 7 gates passed.
```

QA: the `fixes` task's scripted pass and the QA-153 fix run, 149 scenarios: 149 passed,
0 known, 0 failed; `--check-defects`: 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 11 (1 major, 10 minor) | 11 | 0 | 0 (F-09 major, round 2: taken under L-51, below) | 0 |
| prompt-auditor (2 runs) | opus / high | 2 (2 minor) | 2 | 0 | 0 | 0 |
| qa-engineer (2 runs) | haiku / high | 0 defects, 5 observations | 1 (QA-153 rewritten) | 1 (B-99) | 0 | 1 (observation 1: runner limit, known) |

## Findings

- code review F-01 contract-drift minor: C-F07 applied to another test. Fixed: the done/rm
  concurrency test seeds with `seed_active_tasks`.
- code review F-02 test-weakness minor: two literal database paths, one in a vacuous "nothing
  stored" check. Fixed: `database_path`; the closed-input test asserts no file exists.
- code review F-03 simplification minor: four copies of the path builder. Fixed.
- code review F-04 readability minor: the pipe comments. Fixed.
- code review F-05 contract-drift minor: two end-to-end tests broke the new rule. Fixed: both
  cut (the newer-database and undo checks stay in a stricter end-to-end test and scenarios).
- code review F-06 rule-violation minor: helpers in a conftest imported as a module. Fixed:
  `tests/support/e2e_helpers.py`, named in `testing.md`.
- code review F-07 error-path minor: `schema_version` created a file when missing. Fixed.
- code review F-08 contract-drift minor: design out of date. Fixed.
- code review F-09 correctness major (round 2): QA-153's padding depended on the day of the
  month and would fail from 1 December. Fixed by the QA engineer under L-51 (below).
- code review F-10 docs-sync minor (round 2): design and tasks. Fixed.
- code review F-11 simplification minor (round 2): a duplicate path helper in
  `test_watch_e2e.py`. Fixed.
- prompt audit F-01 ambiguous-instruction minor: the rule's closed list left out the real
  environment. Fixed. F-02 minor: the citation. Fixed.
- QA observations: 1 (the runner does not time commands) known, no action; 2 (autumn
  overlap) is B-01 already; 3 to 5 (`-p 01`, a weekday with a date, `tq when -p` hint)
  went to B-99, placed in polish-cli-wording; QA-153's real-clock wait (about 65 s per pack)
  was added to B-92.
- Mutations run by the Lead: 31 for the cuts (all caught, after two texts were re-found in
  today's code), and 3 for the fixes. Three equivalent mutations dismissed: renaming the
  configured database file (twice), because the tests now read the same configured name as
  `tq`; the helpers were proven instead by pointing them at a missing file (caught).
- Process finding, minor (the Lead's mistake): the Lead ran a mutation of the `/mnt`
  refusal, which the project memory forbids before B-96. The scenarios created
  `C:\tq-test-data-must-never-be-created\tq\tq.db` on the Windows drive at 14:53. The Lead
  removed exactly that file and its two empty folders at about 15:00, and its mutation tool
  now refuses any `/mnt` mutation. B-96 (the root fix) is first in tidy-test-support.
- Process finding, minor: one gate run (15:49, pytest 29 s) failed
  `test_watch_says_how_to_stop_and_ends_with_status_0_on_ctrl_c` with a 20 s timeout after
  Ctrl-C. The next gate and 30 stress runs passed. RK-17's review trigger fired; B-100
  (investigate, never retry) is placed in tidy-test-support.
- Process: no run passed its time box. The QA fix run took about 13 minutes of its 20,
  mostly the 65 s scenario and a background whole-pack run.
- Interaction between parallel runs: the test_cli.py run cut three unit tests that the cuts
  file named as second keepers of end-to-end checks. The behavior scenarios that keep those
  checks exist, and their mutations are caught (`g3-title-join` and others).

## Maker edits to watched paths

Changed (tests, by the test engineer, each from a cuts-file finding):
`tests/unit/test_claude_guard.py`, `tests/unit/test_guard_makers.py`,
`tests/unit/test_guard_search.py`. New: none.

## Decisions for you

None.

## Decisions made for you

Taken under the wave-4 authorization (L-51), each reversible:

- **QA-153 fixed in the second round.** The lifecycle sends a second-round major to you
  unfixed. I fixed it, because the scenario would have failed from tomorrow with no product
  defect and the fix stays inside `qa/`. The QA engineer rewrote it so that every listing
  has one row.
- **Tests added after the review were kept** unless the new rule plainly cuts them. Two were
  cut that way (code review F-05).
- **No ADR for the layer rule.** It refines ADR-05's three layers. It lives in
  `.claude/rules/testing.md` with its source cited.
- **B-100 placed in tidy-test-support**, the next change, rather than retried away.

## Team cost

Agents, change slim-test-layers:

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,088,139 | 1.93 | 0.97 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 261,007 | 0.48 | 0.24 |
| qa-engineer | claude-haiku-5-5 | high | 2 | 8,200,379 | 0.44 | 0.22 |
| test-engineer | claude-sonnet-5-5 | low | 6 | 2,225,704 | 1.46 | 0.24 |

Total 4.31 over 12 runs. The work report counts 12 runs; the two QA-153 fix runs (QA and
test engineer) came after it and are in the ledger at CLOSE. The Lead's session went from
7.43 to 15.28 USD over this change, so about 7.85 USD. The first call was 44,395 tokens of
context. The session is long (two changes so far), so each call re-reads more (L-01);
the wave was asked for as one run.

Estimate against actuals: size large (as estimated); cost about $12.2 (agents 4.31 + Lead
7.85) against $18-32, below the range; time about 62 min from G1 (14:52) to G2 (about
15:54) against 25-60, 2 min over, mostly the QA-153 fix and its 6.5-minute pack runs.

## Tier changes

None.

Accepted by the Lead under L-51.
