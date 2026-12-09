# Proposal

## Why

The test review of 2026-12-09 (`docs/reviews/test-suite/2026-12-09.md`, B-165) found one
major test weakness in the guard tests and several minor ones. CR-A-F01: seven deny tests of
`tests/tooling/unit/test_guard_makers.py` and one of `test_claude_guard.py` assert only
`"gates" in decision.reason`, which any of the three bash lanes' reasons satisfies. The Lead
confirmed on 2026-12-09 that the mutation `scripts/claude_guard.py:85` (`REASONS[mode]` to
`REASONS["test-bash" if mode == "code-bash" else mode]`) survived all 3,830 tests of
`tests/tooling`, `tests/shared` and `tests/team`. Other findings: rows that never reach the
rule they name (CR-A-F02), a test that passes for the wrong reason (CR-A-F03), repeated
write loops and rows (CR-A-F07 to F09) and a stale lane map in a docstring (CR-A-F10).

B-179 carries out proposals P-1 and P-7 of that review. P-7 adds a testing rule on
parametrization and the pytest option `strict_parametrization_ids`, which makes a duplicate
id fail collection instead of being renamed silently.

## What Changes

- **Exact deny assertions:** every bash-lane deny test asserts the whole
  `Decision("deny", REASONS[mode])` through a helper `assert_denied(mode, command)`; the
  write lanes get the equivalent for paths (design D1).
- **Rows:** replace 2 rows so they reach their rule and drop 10 (CR-A-F02); delete one test
  and eight rows that make one check (CR-A-F03); one `WRITE_DENIED` table in place of the
  `Write`/`Edit` loops (CR-A-F07); parametrize the stdlib-name pairs on the folder
  (CR-A-F08); drop seven repeated rows (CR-A-F09); fix the docstring's lane map (CR-A-F10)
  (D2). About 95 lines and 35 cases fewer.
- **Proof:** each kept check fails under its mutation (D3).
- **The testing rule:** one "Data-driven tests" bullet in `.claude/rules/testing.md` (D4).
- **The option:** `strict_parametrization_ids = true` in `pyproject.toml`, with a test that
  reads it (D5).

Options P-1b (an exact-`Decision` `DENIED` and `ALLOWED` table) and P-1c (a lane matrix)
were declined at the review's G2 and are not part of this change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `tq`'s behavior and its specs are unchanged; only tests, one build option and one
rule file change.

## Impact

- Backlog: B-179 (completed by this change)
- Tests: `tests/tooling/unit/test_guard_makers.py`, `test_claude_guard.py`,
  `test_guard_ops.py`, a helper module in `tests/support/`, and one test of the pytest
  configuration in `tests/shared/unit/`.
- Build file: `pyproject.toml` (`[tool.pytest.ini_options]`).
- Rules: `.claude/rules/testing.md` (one bullet).
- Accepted decisions it could contradict: none; the testing rule follows ADR-36 and the
  review's AR-F01.
- No source, spec, agent, skill or hook change.

## Assumptions

- The review settled the scope: P-1b and P-1c are declined, and the narrow reading of ids
  (a row of one short string or number needs none; every other row carries one) was accepted
  by the user at the review's G2.
- A probe on 2026-12-09 collected all 6227 tests with `-o strict_parametrization_ids=true`,
  so no existing test needs a new id for the option.
- Line numbers of rows are those of the review; the rows are named in the review and its
  appendix `docs/reviews/test-suite/2026-12-09-cuts.md`.
