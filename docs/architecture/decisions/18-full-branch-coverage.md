# ADR-18 Specs are the contract; tests come first, in three layers; the product and its scripts are fully branch-covered and type-checked
- status: accepted
- date: 2026-11-27
- origin: gate-script-coverage
- supersedes: ADR-05

## Context

- This record restates ADR-05 with a new gate and replaces it. The ADR rules allow only
  whole-record supersession, so the unchanged rules are carried over in Decision 1.
- ADR-05 set a 90% branch coverage floor, and `pyproject.toml` measured only the
  package: `[tool.coverage.run] source = ["tq"]`, `fail_under = 90`. mypy checked only
  `src/`.
- The helper scripts under `scripts/` (QA runner, cost ledger, architecture and
  spec-review candidates, traceability check, the QA guard hook, and their `*_lib`
  packages) were not measured, so their tests could be lost without a gate failing.
  A code review found two untested paths in new script code that way (BACKLOG B-26).
  They also failed mypy strict with 3 errors in one file.
- Measured 2026-11-27 (coverage 7.17.5, pytest-cov 7.1.0, 1401 tests):
  - `src/tq` was at 100% branch coverage.
  - Many script tests run the script as a subprocess, which coverage does not follow
    by default. Without subprocess measurement, four scripts showed 0% although their
    tests existed.
  - With `patch = ["subprocess"]` and `parallel = true`, the combined total was 98%
    (2207 statements, 40 missed; 578 branches, 20 partial). The suite took 23.6 s
    instead of 21.3 s.
- Scripts are about half of the measured statements. Under one combined 90% floor,
  either area could fall to about 80% before the gate fails.
- pytest-cov enforces only one total (`fail_under`). A floor per area needs a separate
  `coverage report --include=... --fail-under=...` command for each area.

## Decision

1. Unchanged from ADR-05:
   - OpenSpec specs under `openspec/specs/` define the observable behavior; changes go
     through propose, apply and archive.
   - Every `#### Scenario:` has a Gherkin scenario of the same name
     (`scripts/check_traceability.py` fails otherwise; names are unique project-wide).
   - Work is contract-first and test-first: a test is seen failing for the right reason
     before the code that passes it, and a scenario is never edited to make a test pass.
   - Three test layers: unit, behavior (Gherkin through pytest-bdd, in-process with an
     injected clock) and end-to-end (the installed command as a subprocess).
2. Gates: ruff, mypy strict on `src/` and `scripts/`, pytest with a 100% branch coverage
   floor, the traceability check and `openspec validate --strict`.
3. Coverage measures both `tq` and `scripts`, including code run in subprocesses.
   One total floor is enforced. At 100% it implies 100% in every file, so no second
   report command is needed.
4. The only excluded line pattern is the `if __name__ == "__main__":` guard. Any other
   `# pragma: no cover` carries a written reason on the same line. Code that no test can
   reach is removed rather than excluded.
5. Out of reach: this record does not judge what the tests assert. That stays with
   review.

## Options considered

| Option | Why not |
|---|---|
| Keep the gate as it was (`tq` only, 90%) | B-26 stays open: script tests can be lost silently, as review already found. |
| One combined floor over `tq` and `scripts` at 90% | Scripts are about half of the statements, so either area can fall to about 80% unseen. In practice this loosens ADR-05's floor for `tq`. |
| 90% for each area separately | Protects each area, but needs a second report command in the gate list (`CLAUDE.md`, profile, README). It also leaves about 8 to 10 points of untested room in areas that are at 98% to 100% today. |
| **One combined floor at 100% branch, `__main__` guard excluded (chosen)** | One command and an unchanged gate list. No area can hide another. The cost was closing 40 statements and 20 partial branches. |

## Consequences

- Easier: a lost test anywhere in `src/tq` or `scripts/` fails the gate, and the gate
  list stays one `pytest --cov` line.
- Harder:
  - Every new branch needs a test before it passes the gate. Defensive branches must be
    tested, removed, or excluded with a written reason.
  - The suite is about 2 s (11%) slower.
- A test that runs a script as a subprocess must pass the parent environment on to it
  (`env={**os.environ, ...}`). Otherwise coverage cannot follow the run and its lines
  count as untested.
- The end-to-end runs of the installed `tq` are not measured, because the tool install
  is a separate environment without coverage. `tq` is fully covered in-process.
- The `coverage` package needs version 7.10 or later, the first release with
  `patch = ["subprocess"]`. This was checked on 7.9.2 and 7.10.0. The dev group
  states that lower bound.
- `tests/shared/unit/test_coverage_gate.py` fails if a coverage or mypy setting is loosened,
  or if a pragma has no reason.
