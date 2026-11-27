# Design

## Context

See proposal.md. Facts measured on 2026-11-27 (coverage 7.17.5, pytest-cov 7.1.0, 1401 tests):

- `pyproject.toml`: `[tool.coverage.run] source = ["tq"]`, `branch = true`;
  `[tool.coverage.report] fail_under = 90`. The floor comes from ADR-05.
- `src/tq` is at 100% branch coverage.
- Script tests in `test_traceability.py`, `test_spec_review_candidates.py`,
  `qa/test_qa_run_cli.py`, `test_architecture_candidates.py` and `test_claude_guard.py` run
  the script as a subprocess. Coverage does not follow subprocesses by default.
- With `patch = ["subprocess"]` and `parallel = true` (tried with a scratch config), the
  combined total is 98%: 2207 statements with 40 missed, and 578 branches with 20 partial.
  Files below 100%: `claude_guard.py` 81%, `architecture_candidates.py` 87%,
  `qa_lib/files.py` 88%, `qa_lib/explore.py` 89%, `qa_lib/selection.py` 95%,
  `check_traceability.py`, `arch_lib/checks.py` and `arch_lib/source.py` 96%,
  `agent_costs.py` 97%, and `qa_lib/runner.py`, `qa_lib/sandbox.py`,
  `qa_lib/transcript.py`, `team_lib/ledger.py`, `qa_run.py` and
  `spec_review_candidates.py` at 98-99%.
- No `# pragma: no cover` exists in `src/`, `scripts/` or `tests/`.
- `.coverage` and `.coverage.*` are already git-ignored.

## Goals / Non-Goals

**Goals:**
- `scripts/` is type-checked with mypy strict like `src/` (G1 answer 2; 3 errors in
  `qa_lib/sandbox.py` today).
- A lost test anywhere in `src/tq` or `scripts/` fails the gate.
- The gate stays one `uv run pytest --cov` command.
- A fitness test fails if the coverage settings are loosened.

**Non-Goals:**
- Product behavior. `tq` is untouched, so there are no specs, Gherkin or end-to-end
  changes.
- Rewriting script tests that already run as subprocesses. They are measured as they are.
- Measuring `tests/support/`. That is test code.

## Decisions

**ADR-18 (proposed; draft from `/architect decide`; the user chose 100% and mypy on scripts at G1): one combined floor of 100% branch
coverage over `tq` and `scripts`.**
- Subprocesses are measured.
- Only the `if __name__ == "__main__":` guard is excluded.
- Any other `# pragma: no cover` carries a reason on the same line.
- Code no test can reach is removed, not excluded.

At 100%, one total works like a floor per area: no area can hide another, and no second
report command is needed. The options weighed are listed below.

| Option | Why not |
|---|---|
| Keep the gate as it is (`tq` only, 90%) | B-26 stays open. |
| One combined floor at 90% | Scripts are about half of the measured statements, so either area could fall to about 80% unseen. |
| 90% per area | Needs a second report command in every gate list, and leaves about 10 points of untested room in areas that are at 98-100% today. |

ADR-18 restates ADR-05 with the new floor, because `.claude/rules/adr.md` allows only
whole-record supersession. It is written `proposed` during BUILD **without** the
`supersedes` link. The test `test_arch_docs.py` requires both links to be set together,
and ADR-05 must not be marked superseded before the user accepts. On "accept" at G2,
ADR-18 gets `supersedes: ADR-05`, and ADR-05 gets `status: superseded` and
`superseded-by: ADR-18`.

**Configuration (`pyproject.toml`).**
- `[tool.coverage.run]`: `source = ["tq", "scripts"]`, `branch = true`,
  `patch = ["subprocess"]`, `parallel = true`.
- `[tool.coverage.report]`: `fail_under = 100`, and
  `exclude_also = ['if __name__ == "__main__":']`.
- `[tool.mypy]`: `files = ["src", "scripts"]`, and `mypy_path = "tests"`, because the
  QA sandbox imports the old-database builders from `tests/support` (corrected during
  apply).
- The dev group requires `coverage>=7.10`, the first release with
  `patch = ["subprocess"]`. This was checked in clean environments: 7.9.2 lacks the
  option and 7.10.0 has it (corrected during apply).

**Fitness test (`tests/unit/test_coverage_gate.py`, cites ADR-18).** It reads
`pyproject.toml` with `tomllib`, or on Python 3.10 with the dev-only `tomli` backport, so
it never skips (corrected during apply, code review F-03 and F-09).
It asserts:
- `branch = true`, `source` containing `tq` and `scripts`, `patch` containing
  `subprocess`, `parallel = true` and `fail_under = 100`;
- no `omit` or `include` in the coverage run or report settings, `exclude_also` equal to
  the `__main__` guard alone, and no `exclude_lines` or `partial_branches` override
  (added after code review F-01);
- mypy `strict = true`, `files` containing `src` and `scripts`, no mypy `exclude`, and no
  override that sets `ignore_errors` or `strict = false` (code review F-01 and F-10);
- no `--no-cov`, `--cov-fail-under` or `--cov-config` in the pytest `addopts`, as a string
  or a list (code review F-01 and F-10);
- no `.coveragerc`, `mypy.ini`, `.mypy.ini`, `setup.cfg`, `tox.ini` or `pytest.ini` that
  would take priority over `pyproject.toml` (code review F-10);
- every coverage pragma in `src/` and `scripts/` has a reason after it on the same line.
  That includes every spelling coverage accepts (`# pragma nocover`, `# PRAGMA: NO COVER`)
  and `# pragma: no branch` (code review F-02).

Each checker is first tested on an inline sample that breaks it, so that it can fail.

**Closing the gaps.** Each uncovered line gets a unit test that reaches it through the
script's `main(argv)` or its library function, in-process where that is simpler. A line
that no test can reach is deleted, and the deletion is listed at G2.

**Test strategy per layer.**
- Unit: everything in this change. That covers the fitness test and the new script tests.
- Behavior and end-to-end: unchanged. The end-to-end runs of the installed `tq` are not
  measured: the tool install is a separate environment without coverage. `tq` is at
  100% in-process anyway.
- Lint and type tools: ruff (`--no-cache`) on the whole repository, unchanged; mypy strict now
  on `src/` and `scripts/` (`[tool.mypy] files`), extended at G1.

**Package tree.** No new modules under `src/`. One new test file:
`tests/unit/test_coverage_gate.py`. There are no new abstractions.

## Risks / Trade-offs

- [A remaining gap is awkward to test, such as an OS error in the hook guard.] The
  guard's `main` takes its input as an argument, so errors can be injected through it.
  If a gap still cannot be reached, the code is removed or excluded with a written reason,
  not by lowering the floor. Each case is listed at G2.
- [100% makes every new branch need a test.] This already holds for `tq` in practice.
  Builder agents (Stage 3) will meet the same floor.
- [The suite is about 2.3 s (11%) slower.] Accepted.
- [`patch = ["subprocess"]` depends on the coverage version.] An explicit lower bound in
  the dev group covers it.

## Migration Plan

Configuration and tests only. Rollback is a revert.
