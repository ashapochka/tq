# ADR-36 A plain gate run stays full; `--changed` runs only the test sets the working tree's changes select, for the makers and `green`; VERIFY and `fixes` run the full gate
- status: accepted
- date: 2026-12-05
- origin: split-test-sets
- supersedes: ADR-26

## Context

- ADR-26 decision 3 set the trigger for area sets: the gate's pytest line above 30 s as the
  median of 3 runs. Two full runs on 2026-12-05 took 44.9 s and 46.9 s wall for 5171 tests
  (`--numprocesses=auto --dist=loadfile`). The trigger has fired; RK-08 says each change adds
  tests and time.
- ADR-26 decision 2 ("every run of the gate command runs the whole suite; no set, marker,
  path, `-k` or `-m` ever narrows it") and decision 3 ("the makers' gate runs and `fixes` stay
  full") do not fit the user's decisions below. A decision is superseded, not rewritten
  (`.claude/rules/adr.md`), so this record replaces ADR-26 and carries its decisions 1 and 4
  forward.
- The user's decisions:
  - 2026-12-04: top-level area folders `tests/product`, `tests/tooling`, `tests/records` and
    `tests/shared` (done in move-tests-into-areas); the makers' gate runs and the `green` task
    run only the sets their changed files select; a full gate at VERIFY and in `fixes`.
  - 2026-12-05 (RK-35): tests that read two areas move to `tests/shared`, which runs with every
    set; record paths are not mapped to the tooling set.
  - 2026-12-05: a plain run of the gate command stays full; an opt-in option `--changed` runs
    only the selected sets; the makers and `green` use it.
- Set timings, 2026-12-05, `--numprocesses=auto --dist=loadfile`, before the RK-35 moves:

  | Run | Time | Tests | Coverage |
  |---|---|---|---|
  | `tests/product tests/shared --cov=tq` | 25.2 s | 2340 | 100% of tq |
  | `tests/tooling tests/shared --cov=scripts` | 30.2 s | 2859 | 100% of scripts |
  | `tests/records tests/shared --no-cov` | 5.3 s | 710 | not measured |

  From the counts, `tests/shared` holds about 369 tests, and every set pays for them.
- ADR-18 decision 3: one total floor, which at 100% implies 100% in every file; `--cov=tq` or
  `--cov=scripts` applies that same floor to one package.
- The gate's pytest argv is one tuple in `scripts/run_gates.py`; its fitness checker is
  `gate_argv_problems` in `tests/shared/unit/test_coverage_gate.py`.
- Product tests import one script module, `qa_lib.old_database` (ADR-26 Context).
- Doc, record and rule tests check files, not measured lines: a run that skips them still
  reports 100%. Skipping them is caught only by running them, never by coverage.

## Decision

1. **Workers (carried from ADR-26 decision 1).** `pytest-xdist` stays in the `dev` group only.
   Workers are turned on only in the gate command's pytest argv (`--numprocesses=auto
   --dist=loadfile`), never in `addopts`. The `red` task and plain `pytest` runs are unchanged.
   The maker guard admits `--numprocesses=`.
2. **A plain run is the gate.** `uv run python scripts/run_gates.py` with no option runs the
   whole suite with `--cov`, under ADR-18's settings, unchanged. No set, marker, path, `-k` or
   `-m` narrows it. "The gate" in ADR-18, the profile's Gates and every acceptance means this
   run.
3. **`--changed` is an opt-in check, not the gate.**
   - It runs every other gate (sync, ruff, mypy, traceability, openspec validate) in full. Only
     the pytest gate is narrowed, to the selected area folders plus `tests/shared`, which always
     runs.
   - Coverage follows the selected sets:

     | Selected sets | Coverage option |
     |---|---|
     | product and tooling | `--cov` |
     | product, with or without records | `--cov=tq` |
     | tooling, with or without records | `--cov=scripts` |
     | records only | `--no-cov` |

   - When every set is selected, the pytest argv is exactly the plain gate's.
   - The report names the sets it ran on a `Test sets:` line before the gate lines, so a
     narrowed pass is never read as a full one.
4. **The changed paths:** git's working-tree changes against `HEAD`, staged or not, deletions
   included, both sides of a rename (`git diff --name-only --no-renames HEAD`), plus untracked
   files that are not ignored (`git ls-files --others --exclude-standard`). A change stays
   uncommitted until CLOSE, so later task groups also select the sets of earlier ones. No
   changed path, or a git that fails (exits non-zero, is missing or hangs past its timeout),
   selects every set, and the report's `Test sets:` line says which of the two it was.
5. **One fixed table in `scripts/gate_sets.py`** maps a path to areas, the first matching row
   winning:

   | Paths | Areas |
   |---|---|
   | `scripts/qa_lib/old_database.py` | product and tooling |
   | `src/tq/`, `tests/product/` | product |
   | `scripts/`, `notebooks/`, `tests/tooling/` | tooling |
   | `BACKLOG.md`, `PLAN.md`, `README.md`, `STRUCTURE.md`, `CLAUDE.md`, `docs/`, `openspec/`, `qa/`, `.claude/`, `tests/records/` | records |
   | any other path (`tests/shared/`, `tests/support/`, `tests/fixtures/`, `tests/conftest.py`, `pyproject.toml`, `uv.lock`, ...) | every area |

   `run_gates.py` only reads the table; it holds no path rule of its own. `gate_sets.py`
   decides what the gate runs, so it is a check script (ADR-31): in the profile's check
   scripts and watched paths, and in `lane_ops.CHECK_INPUTS`.
6. **The area rule (RK-35).** A test lies in the area whose files it reads, imports or runs. A
   test that reads, imports or runs files of two areas, or the whole repository, lies in
   `tests/shared`. The one exception: product tests may import a script module that the table
   also maps to product (today `qa_lib.old_database`). Fixtures under `tests/fixtures/` or
   `tmp_path` and the harness under `tests/support/` belong to no area.
7. **Who runs what.** The makers' gate runs and the `green` task run `run_gates.py --changed`;
   the maker guard admits that exact command and the plain one. The `verify` and `fixes` tasks
   run the plain gate command, so a set a narrowed run skipped is caught at VERIFY at the
   latest. The Lead's own checks and every acceptance use the plain gate.
8. **Fitness tests.** FT-1 to FT-3 are carried from ADR-26 decision 4.
   - FT-1, `tests/shared/unit/test_coverage_gate.py`: the plain pytest argv keeps `--cov` and
     holds no word outside `GATE_WORDS`.
   - FT-2, same file: `testpaths` is `["tests"]`.
   - FT-3, same file: `addopts` starts no workers.
   - FT-4, same file: for every selection short of every area, the `--changed` argv keeps the
     worker options, holds exactly the selected area folders and `tests/shared`, and the
     coverage option of decision 3, and no other word (no `-k`, `-m`, `-p`, `--lf`,
     `--override-ini`); every area gives the plain argv. Tested first on samples that break it.
   - FT-5, `tests/tooling/unit/test_gate_sets.py`: each row of decision 5 maps as stated; an
     unclaimed path selects every area; the changed paths of a throwaway repository include a
     staged edit, an unstaged edit, a deletion, both sides of a rename and an untracked file,
     and leave out an ignored one; a failing git selects every area.
   - FT-6, `tests/tooling/unit/test_flow.py`: `verify` and `fixes` run the plain gate command;
     `green` runs it with `--changed`.
   - FT-7, `tests/tooling/unit/test_guard_makers.py`: the maker guard admits the plain gate
     command and the exact `--changed` command, and refuses `--changed` with any other word.
   - FT-8, `tests/shared/unit/test_test_areas.py`, the area rule by imports (syntax tree): no
     test under `tests/tooling` or `tests/records` imports `tq`; no test under `tests/product` or
     `tests/records` imports a script module, except decision 6's exception. Tested on samples
     that break each part. An offender moves to `tests/shared`; the rule is not loosened.
   - What the tests cannot see, so review owns it: a file read by path (a path built from
     parts, a glob over the root, a records path named in a test), another area's code run
     as a subprocess, and another area's code imported through a `tests/support/` module. VERIFY's full gate stays the backstop.
9. **Out of reach.** No per-area coverage floor (ADR-18 is unchanged). The QA pack's selection
   (ADR-28) is not affected. No selection by measured dependencies.

## Options considered

| Option | Why not, or why chosen |
|---|---|
| Keep ADR-26: every gate run full, sets only in `green`, a full step at VERIFY | Saves at most one of two full runs per task group, since the makers still run the full gate; the user decided on 2026-12-04 that the makers use the sets too |
| Sets as the gate command's default, a full run by an option | A plain run would no longer mean "the gate"; every documented gate line would change meaning, and a forgotten option at VERIFY would pass narrowed; the user chose opt-in on 2026-12-05 |
| **Opt-in `--changed`; plain run full; full gate at VERIFY and in `fixes` (chosen)** | One command and one more guard entry; "the gate" keeps its meaning; the narrowing is visible in the argv and the report; a skipped set is caught at VERIFY |
| A second command for set runs, beside `run_gates.py` | A second gate list to keep equal to the profile's and a second command for the guard; adds nothing an option does not |
| Area sets with per-area coverage floors in the gate | Rejected in ADR-26 and still true: record and rule tests cover no measured line, so skipping them passes without a sign |
| Map record paths to the tooling set too, instead of moving two-area tests | The user decided against it on 2026-12-05 (RK-35); every record edit would run the tooling set (30.2 s) |
| Sets told apart by markers from a per-file mapping | Rejected in ADR-26 and still true: a second table to keep current, and a test's set is not visible from its path |
| A fitness test on path literals (records paths named in tooling or product tests) | Tooling tests build record-shaped files with the same names under `tmp_path`, so it would flag them falsely; review and VERIFY's full gate own file reads |

## Consequences

- **Easier.** A narrowed run against a full run of about 46 s: product only 25.2 s (about 45%
  saved), tooling only 30.2 s (35%), records only 5.3 s (89%); product and tooling, or any
  every-area path, the full time. The plain gate, ADR-18's floor and every acceptance are
  unchanged.
- **Harder.** A break in an unselected set shows only at VERIFY, and fixing it redoes a task
  group (RK-35). Since changes stay uncommitted until CLOSE, a change that has touched both
  product and tooling runs at full time in its later groups. Every set pays for
  `tests/shared`; moving more two-area tests there raises every set's time. A narrowed run can
  fail on coverage the full gate meets (RK-36): the Lead runs the plain gate before briefing a
  fix for it.
- **Changes now (split-test-sets):** `scripts/gate_sets.py` (new) and `--changed` in
  `scripts/run_gates.py`; `green` and `verify` in the workflow tasks; the maker guard; FT-4 to
  FT-8; the RK-35 moves into `tests/shared`; the profile's Scripts ("makers run it with
  `--changed`") and its Gates citation; `.claude/rules/testing.md`'s area wording, cited as
  ADR-36; the `(ADR-26)` citation in `CLAUDE.md`; the makers' agent files and the
  `change-lifecycle` text that name the makers' gate command; ADR-26 superseded at CLOSE.
- **Amended by ADR-38** (move-team-records): the team scripts read `STRUCTURE.md` at run
  time, so a change to it selects the records and tooling sets.
- **Deferred.** The three sets are re-measured after the RK-35 moves, and at each retro beside
  the suite times. Revisit when a set's median passes 30 s, or when a VERIFY gate fails in a
  test whose set the change did not select.
- Amended by ADR-39 (move-team-scripts): decision 5 gains the `tests/team/` row and "tooling brings team"; decision 3 the `team` coverage options; decision 6 the `tests/team` rule and the exception that a tooling test may import a core module; FT-4, FT-5 and FT-8 extended to the fifth area and the second import root.
