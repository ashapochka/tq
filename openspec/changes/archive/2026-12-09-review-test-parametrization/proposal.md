# Proposal

## Why

The user asked (B-165): "review the tests to determine whether and how it is possible to
reduce the number of tests (code) to maintain by more actively using test parametrization
and esp. data driven tests (e.g. if you have three tests mostly different in terms of
against of which specific data test the same functionality, we should prefer to replace
them with one test parametrized with three data rows). use solution architect and code
reviewer to do this review, but also use stack evaluator to check for best practices on the
internet".

The suite at PROPOSE (2026-12-09): 203 test files, about 49,600 lines under `tests/`, 3,247
`def test_` functions, 524 `pytest.mark.parametrize` uses, and 15 feature files with no
Scenario Outline. Per area, files / test functions: product 84 / 827, tooling 36 / 1,060,
records 9 / 251, team 39 / 770, shared 35 / 339. The user's example:
`tests/records/unit/test_spec_review_records.py` holds 47 test functions, many of which each
break one field of a sample and expect one problem line.

## What Changes

- **Measurements** by a scratchpad measuring run (design D2).
- **A code review of the areas with the most to gain**: up to three `code-reviewer` runs
  (D3); one always covers the pilot file.
- **An architecture audit** of how parametrization fits the test suite, by the
  `solution-architect` (D4).
- **A best-practice survey** from sourced web evidence, by the `stack-evaluator` (D5).
- **A pilot**: the test engineer rewrites `tests/records/unit/test_spec_review_records.py`
  with parametrized, data-driven tests, proving the saving (D6).
- **A saved report**, `docs/reviews/test-suite/2026-12-09.md`, with its appendix
  `docs/reviews/test-suite/2026-12-09-cuts.md` (the map entry for `docs/reviews/test-suite/`
  already covers both names), and ranked proposals. Each proposal the user accepts at G2
  becomes a backlog item with an estimate, placed in the plan (D7, D8). Rewriting the rest
  of the suite is later changes.

Every proposal and the pilot must keep 100% branch coverage of the source and scripts, a
Gherkin scenario named as each spec scenario, the three test layers, every check a cut case
made (proven by a mutation), and readable failures through case ids (D1).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `tq`'s behavior and its specs are unchanged; the pilot changes one test file only.

## Impact

- Backlog: B-165 (completed by this change)
- Records: the report `docs/reviews/test-suite/2026-12-09.md` and its appendix
  `2026-12-09-cuts.md`, `BACKLOG.md`, `PLAN.md`.
- Tests: the pilot file `tests/records/unit/test_spec_review_records.py` only.
- Accepted decisions it could contradict: ADR-36 (test sets and areas) and
  `.claude/rules/testing.md` if a proposal changes how tests are written; such a proposal is
  a backlog item for a later change, never applied here.
- No code, spec, agent, skill or configuration change.

## Assumptions

- The architecture audit is scoped to the tests, so it writes no health-log entry and does
  not mark the architecture candidates (they track the source).
- The measurement scripts and the coverage data stay in the session scratchpad and are not
  committed.
- The architect runs at its default tier.
