# Tasks

Backlog items: group 1 serves B-96, group 2 serves B-77, group 3 serves B-48, group 4
serves B-100, group 5 serves all four. Groups 1 to 3 have one test-engineer run each, on
different files, at the same time (group 2 touches `tests/conftest.py`; group 1 does not).
All groups change tests only, except group 4 (the Lead's stress run) and group 5 (records).

## 1. The `/mnt` location (test engineer)

- [x] 1.1 Tests, as design.md D1 says: the constant, the two step patterns, the feature
  file's six GIVEN lines.
  - Tests: `tests/features/failure_reporting.feature`, `tests/support/steps_common.py`,
    `tests/support/steps_failures.py`.
  - Reuse: the existing steps.
  - Design: D1; delta spec `openspec/changes/tidy-test-support/specs/failure-reporting/spec.md`.
  - Signatures: none new.
  - Red: the six scenarios pass on the current product by design (the refusal works).
  - Run: `uv run pytest tests/features/test_failure_reporting.py -q --tb=line -rf`.

## 2. Shared test support (test engineer)

- [x] 2.1 Tests, as D2 says.
  - Tests: new `tests/support/cli_runner.py`, `tests/support/git_repo.py`,
    `tests/support/qa_fakes.py`, `tests/support/hook_payloads.py`,
    `tests/unit/test_git_helper.py`; `tests/conftest.py`; the files that use them (import
    swaps).
  - Reuse: today's copies of each helper.
  - Design: D2.
  - Signatures: as D2.
  - Red: `tests/unit/test_git_helper.py`'s sample test passes by design and its real-tree
    test fails until every writing git call goes through the helper (red for the right
    reason first, then green in the same run); the Lead runs AR-F05's mutation.
  - Run: `uv run pytest tests/unit -q --tb=line -rf`.

## 3. Layer edges (test engineer)

- [x] 3.1 Tests, as D3 says.
  - Tests: `tests/unit/test_architecture.py`.
  - Reuse: its own module walk.
  - Design: D3.
  - Signatures: none new (helpers in the test file).
  - Red: the sample "storage imports tq.render" is reported; the real tree passes; the Lead
    adds `import tq.render` to a `storage` module as a mutation.
  - Run: `uv run pytest tests/unit/test_architecture.py -q --tb=line -rf`.

## 4. `watch` and Ctrl-C (Lead)

- [x] 4.1 The stress run of D4, and what it decides.

## 5. Rules and records (Lead)

- [x] 5.1 `.claude/rules/testing.md` names the four support modules (D2). Run:
  `uv run python scripts/run_gates.py`.
