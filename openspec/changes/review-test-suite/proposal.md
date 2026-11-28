# Proposal

## Why

The test suite has grown to 3,496 tests (3,210 unit, 194 behavior, 92 end-to-end; about
24,000 lines), and the pytest gate takes about 44 s, run several times in every change.
About half of the unit tests check the team's own tooling (`test_guard_makers.py` alone
holds 475, `test_claude_guard.py` 213). The test engineer is the second-largest agent cost
after the code reviewer ($25.58 over 49 runs since 2026-11-26), and every red run it makes
costs Lead calls to check. The user asked (B-67): "run review of the tests with code
reviewer and architect, review the performance and internal workflow of the test engineer,
the intent being to optimize testing time, number of tests, cost of the test engineer
without loosing testing quality and completeness of the coverage".

## What Changes

- **Measurements** of the whole suite, by scratchpad scripts the Lead runs: tests, files
  and lines per layer and area; time per test and per area; which tests cover the same
  branches (coverage contexts); the most parametrized tests; and the gate runs each change
  makes (design D2).
- **A code review of the hot areas**: up to three `code-reviewer` runs over the areas the
  measurements rank highest, each given its files and figures (D3).
- **An architecture audit of the test suite** by the `solution-architect`: the three layers,
  the support code and fixtures, and where the tooling tests belong (D4).
- **A review of the test engineer's work**: the Lead's analysis of its runs in the cost
  ledger and work records, and one reviewer run over digests of six of its run transcripts
  (D5).
- **A saved report**, `docs/reviews/test-suite/2026-11-28.md`, with the measurements, the
  findings and ranked proposals (agent cost saved per change first, then gate time, then
  test count). Each proposal the user accepts at G2 becomes a backlog item with an
  estimate, placed in the work plan (D6, D7). Making the cuts is a later change.

Every proposal must keep 100% branch coverage of the source and scripts, every spec
scenario's Gherkin test, the three test layers, and a mutation that proves each cut loses
no check (D1).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change reviews and proposes only. `tq`'s behavior, its specs, code and tests
are unchanged.

## Impact

- Backlog: B-67 (completed by this change)
- Records: the new report `docs/reviews/test-suite/2026-11-28.md` and its appendix
  `2026-11-28-cuts.md` (added during apply, design D6), their line in
  `STRUCTURE.md`, `BACKLOG.md` (B-67 closed, one item per accepted proposal), `PLAN.md`.
- Accepted decisions it could contradict: ADR-19 (maker lanes) and the testing rules
  (`.claude/rules/testing.md`) if a proposal changes how tests are written or layered; such
  a proposal is a backlog item for a later change, never applied here.
- No code, spec, agent, skill or configuration file changes. Amended at G2 by the user's
  "accept": two test cases close the review's major gaps A-F09 and C-F05 (design D8).

## Assumptions

- The architecture audit is scoped to the tests, so it writes no health-log entry and does
  not mark the architecture candidates (they track the source).
- The measurement scripts and the transcript digests stay in the session scratchpad and are
  not committed; the digests may hold prompt text.
- The architect runs at its default tier (opus / medium): the audit is of the tests, not the
  application, so the fable raise for an audit is not used.
