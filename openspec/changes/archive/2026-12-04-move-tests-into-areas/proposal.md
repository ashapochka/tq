# Proposal

## Why

ADR-26 decision 3 names the area folders (`product`, `tooling`, `records`, `shared`) that let a
change run only the test sets it touches. The next change, split-test-sets (B-98), builds the
set selector, but about 155 test files still sit in `tests/unit`, `tests/features` and
`tests/e2e`, so it would have to move the files and select the sets in one change. The user
(interview at split-test-sets' PROPOSE, 2026-12-04) cut it in two: this change only moves the
files and fixes every path that names them, with every gate run still full, so the move is
checked alone by the suite's count and its 100% coverage. The same change makes the notebook
runner's tests start fewer kernel runs (B-123, the gate's accepted 7.0 s growth) and stops one
of them reading a stray stderr line as the runner's summary (B-126), because both rework the
same five test files, which move here.

## What Changes

- **Every test file moves into an area folder** with `git mv` (history follows, no basename
  changes), to `tests/<area>/<layer>/...`:
  - `tests/product/{unit,features,e2e}`: what exercises `src/tq`;
  - `tests/tooling/unit`: what exercises `scripts/`;
  - `tests/records/unit`: what reads the team's and the project's documents;
  - `tests/shared/unit`: what reads two areas or the whole repository (it will run with every
    set), among them `storage/test_old_database.py` (B-98) and `qa/test_sandbox.py`.
  - `tests/conftest.py`, `tests/support/` and `tests/fixtures/` stay in place. The folder names
    `unit`, `features` and `e2e` stay the layer markers' source. The autouse `utc_time_zone`
    fixture moves from `tests/unit/conftest.py` into `tests/conftest.py` and applies to a test
    whose layer folder is `unit`.
- **A layout fitness test** (`tests/shared/unit/test_test_layout.py`, new) fails when a test
  file lies outside `tests/<area>/<layer>/`, when `features` or `e2e` lies outside `product`,
  when an old folder `tests/unit`, `tests/features` or `tests/e2e` exists, or when a
  `conftest.py` lies anywhere but the two known places.
- **The paths that name test folders** are updated, and nothing else: `pyproject.toml`
  (`bdd_features_base_dir`), `scripts/check_traceability.py`, `scripts/arch_lib/checks.py`'s
  comment, `scripts/suite_times.py` (`layer_of` and `area_of`, whose ids now start
  `tests/<area>/<layer>/`), the tests that name a moved path, and the live instruction files
  (the profile, `STRUCTURE.md`, `README.md`, rules, agents, commands, one skill line).
- **B-123, fewer kernel runs** in the runner's tests: one runner call per module fixture where a
  check does not need its own run. Target: 14 notebook runs or fewer (16 today).
- **B-126**: `tests/support/notebook_runs.py` `run_main` returns what `main` printed on stdout
  only and no longer redirects stderr; the summary checks keep reading the last stdout line.
- Every gate run stays full. The suite's test count is the parent's plus the layout test, and
  coverage stays at 100% of branches.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a tooling change (`skip_specs: true`): `tq` and its specs do not change.

## Impact

- Backlog: B-123, B-126. Related, not completed: B-98 (split-test-sets, next).
- Decision: ADR-26 decision 3 (the area folders), unchanged here; its rule 2 is amended in
  split-test-sets.
- Tests (test engineer, one layout-test run, five moving runs and one kernel-tests run): all of `tests/` except
  `tests/support/` and `tests/fixtures/`; the new `tests/shared/unit/test_test_layout.py`; the
  five kernel test files of the runner and `tests/support/notebook_runs.py`.
- Devops engineer: `pyproject.toml`, `scripts/check_traceability.py`,
  `scripts/arch_lib/checks.py`, `scripts/suite_times.py`.
- Lead: `docs/team/profile.md`, `STRUCTURE.md`, `README.md`, `.claude/rules/{testing,architecture,
  storage,adr}.md`, `.claude/agents/{software,test,devops}-engineer.md`,
  `.claude/commands/{stack,architect}.md`, `.claude/skills/team-retro/SKILL.md`, `PLAN.md`,
  `BACKLOG.md`; corrected during apply: the lessons record's live `applied in` paths, the path
  pointers in the ADRs, the risk register, the roster and `qa/README.md` (design D3), and the
  docstring of `scripts/team_lib/kpi_outliers.py` (devops engineer).
- Not changed: the product, its specs, the guard scripts, `.claude/settings.json` (the Lead
  reports whether it names a test path), `docs/team/test-times.csv` (rewritten at the next
  retro), archived changes, the retro log, the lessons record's evidence text and closed backlog items
  (records of the past keep the old paths).

## Assumptions

- A moved test that is no longer collected shrinks the suite without a failure: the Lead records
  `pytest --collect-only -q` counts before the moves, and the count after the change equals the
  parent's plus the layout test (design, Test strategy).
- A moved file keeps its `--dist=loadfile` grouping (RK-17): the grouping is by file.
- The source of the `-----` line in B-126 was not found (the runner prints no such text). If the
  test fails that way again, B-126's trigger reopens it.
- The kernel tests pass on the current code by design (the rework only shares runs): the Lead
  proves each reworked check by a mutation (`mutation-spot-check`).
