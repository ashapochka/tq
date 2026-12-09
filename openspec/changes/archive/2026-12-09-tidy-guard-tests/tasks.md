# Tasks

Backlog items: every group serves B-179.

## 1. Guard tests (test engineer only, no maker)

Test-only: the tests pass on today's code by design; red means each kept check fails under
its D3 mutation, which the Lead runs.

- [x] 1.1 Add `tests/support/guard_asserts.py` with `assert_denied` and
  `assert_write_denied` (D1), and use them for every bash-lane and write-lane deny test of
  `test_guard_makers.py` and `test_guard_ops.py`; `test_claude_guard.py:212` compares the
  reason with `REASONS[mode]`.
- [x] 1.2 The rows of D2 in `test_guard_makers.py`: CR-A-F02, F03, F07, F08, F09 and the
  F10 docstring, with ids by the narrow reading.
- [x] 1.3 (Lead) The red check: the CR-A-F01 and CR-A-F02 mutations and each dropped row's
  mutation of the appendix (D3), by `mutation-spot-check`.
  Tests: tests/tooling/unit/test_guard_makers.py, tests/tooling/unit/test_claude_guard.py, tests/tooling/unit/test_guard_ops.py
  Reuse: `tests/support/hook_payloads.py` (`PROJECT`, `bash()`, `write()`); the files' own
  tables and `kind()` helper
  Design: D1, D2, D3
  Signatures: `assert_denied(mode: str, command: str, project: Path = PROJECT) -> None`;
  `assert_write_denied(mode: str, path: str, project: Path = PROJECT) -> None` (both in
  `tests/support/guard_asserts.py`)
  Run: uv run pytest tests/tooling/unit/test_guard_makers.py tests/tooling/unit/test_claude_guard.py tests/tooling/unit/test_guard_ops.py -q --tb=line -rf

## 2. The strict ids option (test engineer, then devops engineer)

- [x] 2.1 (test engineer) The test that `strict_parametrization_ids` is true in pytest's
  configuration (D5); it fails before 2.2.
- [x] 2.2 (devops engineer) Add `strict_parametrization_ids = true` to
  `[tool.pytest.ini_options]` in `pyproject.toml`; the whole suite still collects.
  Tests: tests/shared/unit/test_coverage_gate.py
  Reuse: the `request` fixture of pytest; the file's own helpers
  Design: D5
  Signatures: `test_pytest_makes_a_duplicate_parametrization_id_an_error(request: pytest.FixtureRequest) -> None`
  Run: uv run pytest tests/shared/unit/test_coverage_gate.py -q --tb=line -rf
  Code: pyproject.toml

## 3. The testing rule (Lead)

- [x] 3.1 Add the "Data-driven tests" bullet of D4 to `.claude/rules/testing.md`, and
  `guard_asserts.py` to its shared-support bullet. No test: documentation.
  Design: D4
