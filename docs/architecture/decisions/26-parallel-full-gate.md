# ADR-26 The gate runs every test on parallel workers; every gate run is a full run, and area test sets never stand in for it
- status: superseded
- date: 2026-11-30
- origin: speed-up-test-suite
- superseded-by: ADR-36

## Context

- The gate's `pytest --cov` took 60 to 66.7 s on one of 16 CPUs (3691 tests, 2026-11-30),
  past RK-08's review line and the 60 s triggers of B-78 to B-81. Every maker run and every
  Lead check runs the gate.
- The user asked on 2026-11-29 for test sets that run only when their own area changes
  (product, tooling, docs and records), and asked the architect to decide how ADR-18's 100%
  branch floor holds when a run skips a set.
- ADR-18's floor covers `tq` and `scripts`, subprocess runs included
  (`patch = ["subprocess"]`, `parallel = true`). The doc, record and architecture tests
  check files, not measured lines: a run that skips them still reports 100%.
- Product tests import a script module (`qa_lib.old_database`), and many tooling tests read
  the records, so the areas overlap.
- The `red` task reads pytest's `-rA` summary (RK-07). The makers run the gate command
  itself (ADR-19).
- A trial with `pytest-xdist` (`-n auto`) passed all 3691 tests at 100% in 22.5 s wall.

## Decision

1. `pytest-xdist` joins the `dev` group only. Workers are turned on only in the gate
   command's pytest argv: `uv run pytest --cov --numprocesses=auto --dist=loadfile` (each
   test file on one worker: 2.8 s faster than `--dist load` as the median of three runs).
   They stay out of
   `addopts`, so the `red` task, its `-rA` reading and plain `pytest` runs are unchanged.
   The maker guard admits the `--numprocesses=` option.
2. Every run of the gate command runs the whole suite with `--cov` under ADR-18's settings,
   unchanged. No set, marker, path, `-k` or `-m` ever narrows it. Under workers this fails
   safe: coverage data lost in combining lowers the total and fails the gate.
3. Area sets (step 2) are not adopted now. When they are, they are told apart by folder
   (`product`, `tooling`, `records`, and `shared` for tests that read two areas, which run
   with every set); a path no set claims runs every set; only the `green` task uses them,
   with `--cov=tq` for product and `--cov=scripts` for tooling; `verify` gains a full
   gate-command step, and the makers' gate runs and `fixes` stay full, so a skipped set is
   caught at VERIFY at the latest. Step 2 is adopted when, after step 1, the gate's pytest
   line is above 30 s as the median of 3 runs, or a time box overruns on the gate (L-40).
4. Fitness tests in `tests/shared/unit/test_coverage_gate.py`: the gate's pytest argv keeps
   `--cov` and holds no narrowing option or path; `testpaths` is `["tests"]`; `addopts`
   starts no workers.

## Options considered

| Option | Why not, or why chosen |
|---|---|
| Keep a serial `pytest --cov` | 60-67 s, past every trigger; each change adds about 3 s (RK-08) |
| Workers in `addopts` | Every run, a red run of a few ids included, pays for the worker starts; the `-rA` reading changes under the `red` task (RK-07) |
| Workers in the workflow tasks only | The makers run the gate command itself (ADR-19), so their runs stay serial; a second pytest argv beside the gate's |
| **Workers in the gate command, every gate run full (chosen)** | One argv and one dev dependency; ADR-18 untouched; lost coverage data fails safe; the `red` task untouched |
| Area sets in the gate command, with per-area floors | Record and rule tests cover no measured line, so skipping them passes without a sign; the path-to-set map becomes part of the gate |
| Area sets in `green` now, full run at VERIFY and in `fixes` | Sound, but saves at most one of two full runs per task group, since makers still run the full gate; costs moving about 40 test files and a set selector; adopted as step 2 on its trigger |
| Sets told apart by markers from a per-file mapping | A second table to keep current; a test's set is not visible from its path |

## Consequences

- The gate's pytest line fell from 66.7 s to about 15 s (measured through the gate command in speed-up-test-suite, three runs).
  RK-08 gets its main mitigation.
- A test that shares state or holds a tight wall-clock bound can now fail only under load
  (RK-17): tests own their files under `tmp_path` and bound a wait by a handshake.
- The end-to-end fixture installs `tq` once per worker that runs an end-to-end test.
- The area sets wait for step 2's trigger, kept as a parked backlog item.
- 2026-12-04, move-tests-into-areas: tests lie at `tests/<area>/<layer>/`; the areas are those
  of decision 3, with `features` and `e2e` only under `product`; `conftest.py` only at
  `tests/conftest.py` and `tests/product/e2e/conftest.py`; a test whose layer folder is `unit`
  runs with `TZ=UTC`; `tests/shared/unit/test_test_layout.py` checks the layout. Every gate
  run stays full (rule 2 unchanged). The area rule for a test that reads two areas is decided
  in split-test-sets (RK-35).
