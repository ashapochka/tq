# Proposal

## Why

The test-suite review of 2026-11-28 (`docs/reviews/test-suite/2026-11-28.md` and its
appendix `2026-11-28-cuts.md`) found that one check is often written at two or three layers:

- **B-75.** `.claude/rules/testing.md` says how each layer runs, not what it must check, so
  feature changes wrote their behavior scenarios again end-to-end (flexible due 24 tests,
  priority 16, list 9, done and rm 9), and `tests/unit/test_cli.py` repeats behavior
  scenarios one for one. Some end-to-end checks are vacuous ("nothing stored" that passes
  when the file name is wrong), and their helpers are written per file.
- **B-82.** 815 guard tests are 23% of the suite; 159 ids repeat a value in a second mode or
  table, or are denied by another rule anyway.
- **B-83.** Some guard and sandbox tests cannot fail on the rule they name (operator rows
  other rules deny anyway, ruff option rows whose value reads as a path outside the lane, a
  schema-version test that pins a literal).

Every later change pays for these tests in gate time and in what agents read.

## What Changes

- **A layer rule** in `.claude/rules/testing.md`: a check lives at the lowest layer that can
  make it; an end-to-end test checks only what the installed process adds.
- **The end-to-end cuts** of C-F01 (72 tests) and C-F05 (the `today` test, now covered by
  the unit case added at review-test-suite), C-F06 (one concurrency test), C-F07 (setup by
  `seed_active_tasks`), C-F08 (shared `stored_tasks`, `schema_version` and `start_tq` in
  `tests/e2e/conftest.py`, `stored_tasks` failing on a missing file) and C-F09 (the
  contradicting comments).
- **`tests/unit/test_cli.py`'s one-for-one copies** of behavior scenarios cut.
- **The guard-table trims** of B-F02, B-F04 to B-F08, B-F10 to B-F12, adapted to today's
  guards (the real-data guard and `guard_python.py` were deleted since), and the
  weak-test fixes of B-F09, B-F14 and A-F12.
- Every cut names the test that keeps its check, and the mutation that test catches; the
  Lead runs each mutation before the change is accepted.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Tests and one testing rule change; `tq` and its specs do not.

## Impact

- Backlog: B-75, B-82, B-83
- Tests (test engineer): `tests/e2e/conftest.py`, `tests/e2e/test_add_e2e.py`,
  `tests/e2e/test_flexible_due_e2e.py`, `tests/e2e/test_priority_e2e.py`,
  `tests/e2e/test_command_line_e2e.py`, `tests/e2e/test_list_e2e.py`,
  `tests/e2e/test_done_rm_e2e.py`, `tests/e2e/test_failures_e2e.py`,
  `tests/support/steps_failures.py`, `tests/unit/test_cli.py`,
  `tests/unit/test_guard_makers.py`, `tests/unit/test_claude_guard.py`,
  `tests/unit/test_guard_search.py`, `tests/unit/qa/test_sandbox.py`.
- Rules (Lead): `.claude/rules/testing.md`.
- Records (Lead): `BACKLOG.md`, `PLAN.md`.
- Not changed: the product, its specs, the scripts, the gate.
- Decisions: none. The user's answers at review-test-suite stand: the real 5 s timeout test
  stays (Q3, C-F03 declined) and the protected-script cases stay (Q5, B-F03 declined).

## Assumptions

- A cut is safe when the remaining test the cuts file names catches the mutation it gives.
  Where the guards changed since 2026-11-28 and a finding no longer applies, it is skipped
  and listed, not reinvented.
