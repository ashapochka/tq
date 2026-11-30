# Tasks

Backlog items: group 1 serves B-78, group 2 serves B-79 and B-81, group 3 serves B-80 and
B-81, group 4 serves B-78 to B-81. Groups 1 to 3 have one test-engineer run each; they touch
different files and run at the same time. Group 1 is made green by the Lead
(gate and guard scripts, configuration). Groups 2 and 3 change tests only: the Lead runs
their mutations.

## 1. Parallel workers in a full gate (Lead)

- [x] 1.1 Tests (test engineer), as design.md D2 and D3 say: `gate_argv_problems` with its
  sample tests and the real-gate check, the worker check in `pytest_problems` with its
  samples, the `testpaths` check; `test_the_pytest_gate_runs_on_parallel_workers`; the
  guard rows of D3; A-F06's shorter waits in `test_run_gates.py` (D4).
  - Tests: `tests/unit/test_coverage_gate.py`, `tests/unit/test_run_gates.py`,
    `tests/unit/test_guard_makers.py`.
  - Reuse: `GOOD`, `gate_problems`, `pytest_problems`, `ROOT` in `test_coverage_gate.py`;
    `GATES`, `PYTEST` from `scripts/run_gates.py`; the existing allow and deny tables of
    `test_guard_makers.py` and their helpers.
  - Design: D2, D3.
  - Signatures: `gate_argv_problems(argv: Sequence[str]) -> list[str]` (in the test file);
    `pytest_problems(options: dict[str, Any]) -> list[str]` (in the test file);
    `run_gates.GATES: tuple[Gate, ...]`, `run_gates.PYTEST: str`,
    `Gate(name: str, argv: tuple[str, ...])`;
    `maker_allows(mode: str, tool_input: dict[str, object], project: Path) -> bool` from
    `scripts/guard_makers.py`.
  - Red: `test_the_pytest_gate_runs_on_parallel_workers` fails (no `--numprocesses=auto`);
    the two allowed guard rows fail (denied today); A-F06's edits pass by design (the Lead
    runs their mutations); the real-file fitness checks pass by
    design (red by the mutations "drop `--cov` from the gate argv" and "add `-n auto` to
    addopts", run by the Lead); the sample tests pass (checkers in the test file).
  - Run: `uv run pytest tests/unit/test_coverage_gate.py tests/unit/test_run_gates.py tests/unit/test_guard_makers.py -q --tb=line -rf`.
- [x] 1.2 `pyproject.toml` and `uv.lock`, `scripts/run_gates.py`, `scripts/guard_makers.py`,
  the profile's Gates and `CLAUDE.md`'s gate block (Lead), as D1 and D3 say. Makes 1.1
  pass. Then the distribution-mode measurement of D1. Run:
  `uv run python scripts/run_gates.py`.

## 2. Shorter waits and the QA cuts (test engineer; Lead mutations)

- [x] 2.1 Tests (test engineer), as D4 and D6 say (A-F02, A-F03, A-F04, A-F08,
  C-F02; A-F09's second half, A-F11).
  - Tests: `tests/unit/qa/test_run_directives.py`, `tests/unit/qa/test_sandbox.py`,
    `tests/unit/qa/test_runner.py`, `tests/unit/qa/test_qa_run_cli.py`, `tests/unit/qa/test_selection.py`,
    `tests/e2e/test_failures_e2e.py`.
  - Reuse: each file's own helpers; `docs/reviews/test-suite/2026-11-28-cuts.md` sections
    A and C-F02 for every change, its remaining test and its mutation.
  - Design: D4, D6.
  - Signatures: none new.
  - Red: every edited test passes on the current code by design (`--passing`); the Lead
    runs each mutation in the cuts file and each must be caught.
  - Run: `uv run pytest tests/unit/qa tests/e2e/test_failures_e2e.py -q --tb=line -rf`.

## 3. Scripts tested in-process (test engineer; Lead mutations)

- [x] 3.1 Tests (test engineer), as D5 and D6 say (A-F01, A-F05, B-F01 adapted, A-F07).
  - Tests: `tests/unit/test_lane_fingerprint.py`, `tests/unit/test_review_diff.py`,
    `tests/unit/test_claude_guard.py`.
  - Reuse: each file's own helpers (`run`, `run_script`, `output_of`, `bash`); pytest's
    `monkeypatch` and `capsys`.
  - Design: D5, D6.
  - Signatures: `lane_fingerprint.main(argv: Sequence[str] | None = None) -> int`;
    `review_diff.main(argv: Sequence[str] | None = None) -> int`;
    `claude_guard.main(argv: list[str]) -> int`;
    `claude_guard.decide(mode: str, payload: object, project: Path) -> Decision`.
  - Red: every edited test passes on the current code by design (`--passing`); the Lead
    runs each mutation in the cuts file (A-F01, A-F05, A-F07, B-F01's still-valid lines)
    and each must be caught; the gate stays at 100% coverage with fewer subprocess runs.
  - Run: `uv run pytest tests/unit/test_lane_fingerprint.py tests/unit/test_review_diff.py tests/unit/test_claude_guard.py -q --tb=line -rf`.

## 4. Records (Lead)

- [x] 4.1 ADR-26 and its index row; RK-17 and RK-08's mitigation; `.claude/rules/testing.md`
  (D7, D5); the parked backlog item for ADR-26 step 2; B-78 to B-81 moved to Done at CLOSE.
  Run: `uv run python scripts/run_gates.py` three times, each passing (RK-17).
