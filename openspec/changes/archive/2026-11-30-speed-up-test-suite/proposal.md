# Proposal

## Why

The gate's `pytest --cov` run took 66.7 s on 2026-11-30 (3691 tests, one of 16 CPUs),
past the 60 s watch rule of the plan, RK-08's review line and the triggers of B-78 to B-81.
Every maker run and every Lead check runs that gate, so the whole lifecycle waits on it.
A trial run on the same tree with `pytest-xdist` (`uv run --with pytest-xdist pytest --cov
-n auto`) passed all 3691 tests at 100% branch coverage in 22.5 s.

- **B-78.** Parallel workers, and the test sets per area the user asked for on
  2026-11-29. The user asked the architect to decide how the coverage gate holds when a set
  is skipped (interview, 2026-11-30). The architect's ADR-26 draft: workers in the gate
  command, every gate run full; the area sets later, in `green` only, when a measured trigger
  fires (step 2).
- **B-79.** Tests that wait real time longer than their check needs (the QA runner's lock,
  signal and timeout tests, the gate-order test, the end-to-end lock held past `tq`'s 5 s).
- **B-80.** Tests that start a script as a measured subprocess where an in-process
  `main(argv)` call makes the same check.
- **B-81.** Small cuts in the QA and workflow tests whose check another test makes in full.

## What Changes

- **The gate runs the tests on parallel workers.** `pytest-xdist` joins the `dev` group;
  the gate command's pytest gate becomes `uv run pytest --cov --numprocesses=auto`; the
  profile and `CLAUDE.md` say so. Workers stay out of `addopts`, so the red task and plain
  `pytest` runs are unchanged (RK-07).
- **Every gate run stays a full run** (ADR-26). Fitness tests in
  `tests/unit/test_coverage_gate.py` refuse a gate argv that drops `--cov` or narrows the
  run, and workers in `addopts`.
- **The makers may run the gate's worker option** (`--numprocesses=`) by hand; the maker
  guard allows it.
- **The area sets wait for their trigger** (ADR-26 step 2), as a parked backlog item.
- **Shorter waits** (B-79), **in-process script tests** (B-80) and **small cuts** (B-81),
  each removed or shortened check proven by the mutation the 2026-11-28 review gave.
- **Records:** ADR-26, RK-17 (new), RK-08's mitigation, `.claude/rules/testing.md` (tests
  pass under workers; a script is tested through `main(argv)` with one subprocess test).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change edits the gate command, the maker guard, tests and records. `tq`'s
behavior and specs are unchanged.

## Impact

- Backlog: B-78, B-79, B-80, B-81
- Tests (test engineer): `tests/unit/test_coverage_gate.py`, `tests/unit/test_guard_makers.py`,
  `tests/unit/test_run_gates.py`, `tests/unit/qa/test_run_directives.py`,
  `tests/unit/qa/test_sandbox.py`, `tests/unit/qa/test_runner.py`,
  `tests/unit/qa/test_qa_run_cli.py`, `tests/unit/qa/test_selection.py`,
  `tests/e2e/test_failures_e2e.py`, `tests/unit/test_lane_fingerprint.py`,
  `tests/unit/test_review_diff.py`, `tests/unit/test_claude_guard.py`.
- Code (Lead: gate and guard scripts): `scripts/run_gates.py`, `scripts/guard_makers.py`.
- Configuration (Lead): `pyproject.toml`, `uv.lock`.
- Records (Lead): `docs/architecture/decisions/26-parallel-full-gate.md`,
  `docs/architecture/README.md`, `docs/architecture/risks.md`, `docs/team/profile.md`,
  `CLAUDE.md`, `README.md`, `.claude/rules/testing.md`, `BACKLOG.md`, `PLAN.md`; the wave-4
  authorization in `docs/team/roster.md` and `docs/team/lessons.md` (L-51); the makers'
  option lists in `.claude/agents/software-engineer.md` and `.claude/agents/test-engineer.md`
  (prompt audit F-05).
- Not changed: the product, its specs, the red task, `addopts`, the coverage settings, the
  hooks' configuration, the tiers.
- Decisions: ADR-26 (proposed by the architect, accepted by the Lead under the wave-4
  authorization, L-51).

## Assumptions

- `--numprocesses=auto` uses every CPU. On a machine with fewer CPUs it is still no slower
  than one worker plus start-up.
- The end-to-end session fixture installs `tq` once per worker that runs an end-to-end
  test; the trial run showed it works. The design measures `--dist load` against
  `--dist loadgroup` and keeps the faster, without lock code.
