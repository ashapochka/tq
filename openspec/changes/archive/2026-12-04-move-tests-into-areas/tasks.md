# Tasks

Backlog items: group 4 serves B-123 and B-126; groups 1 to 3 are the move that B-98's change
(split-test-sets) needs. Seven test-engineer runs: A (the layout test), B to F (the moves, one
run per area and layer, L-44; they may run in parallel, their files are disjoint) and G for
group 4. The devops engineer makes group 2 green; the Lead does group 3. Before the moves the
Lead records `uv run pytest --collect-only -q` counts (the parent's) and creates the six empty
destination folders (design.md D1). Every gate run stays full.

## 1. The layout test and the moves (test engineer runs A to E)

- [x] 1.1 Run A: the layout test, as design.md D2 says.
  - Tests: `tests/shared/unit/test_test_layout.py` (new): every `test_*.py` and `*.feature` outside
    `tests/support` and `tests/fixtures` lies at `tests/<area>/<layer>/...`; `features` and `e2e`
    only under `product`; no test, feature or conftest file under `tests/unit`, `tests/features`
    or `tests/e2e`; `conftest.py`
    only at `tests/conftest.py` and `tests/product/e2e/conftest.py`; a sample tree proves the
    walkers find a stray.
  - Reuse: `tmp_path`; the file-walking style of `tests/unit/test_architecture.py`.
  - Design: D2.
  - Signatures: `stray_tests(tests: Path) -> list[Path]`; `old_layer_files(tests: Path) ->
    list[Path]`; `stray_conftests(tests: Path) -> list[Path]` (local helpers).
  - Red: the old folders exist and the files sit in them.
  - Run: `uv run pytest tests/shared/unit/test_test_layout.py -q --tb=line -rf`.
- [x] 1.2 Run B: product unit. First `git mv tests/unit/storage/test_old_database.py
  tests/shared/unit/test_old_database.py`; then `git mv` the folders `cli/`, `domain/`,
  `service/` and `storage/` and the 13 loose product files into `tests/product/unit/`; fix the paths inside the files it moves (D3 test lane), including each
  `Path(__file__).parents[n]` of the design's table.
  - Tests: the moved files, unchanged besides paths.
  - Reuse: `git mv`; the design's table.
  - Design: D1, D3.
  - Signatures: none new.
  - Red: not applicable (a move); the files collect and pass at the new paths.
  - Run: `uv run pytest tests/product/unit -q --tb=line -rf`.
- [x] 1.3 Run C: product features and e2e. `git mv` the 14 modules and 15 `.feature` files into
  `tests/product/features/`, and the 8 modules and `conftest.py` into `tests/product/e2e/`; fix
  the 14 modules' docstrings and `tests/product/e2e/conftest.py:10`.
  - Tests: the moved files. The features fail to collect until `bdd_features_base_dir` moves
    (group 2): expected.
  - Reuse: `git mv`.
  - Design: D1, D3.
  - Signatures: none new.
  - Red: the features fail to collect (old base dir); the e2e tests pass.
  - Run: `uv run pytest tests/product/e2e -q --tb=line -rf`.
- [x] 1.4 Run D: loose tooling files. `git mv` the 21 loose tooling files into
  `tests/tooling/unit/`; fix the paths inside them (D3: the sample paths stay unless a test
  depends on the real layout, with a note in its report of each file left as a sample it could
  not judge) and the `parents[n]` uses of the table.
  - Tests: `test_flow.py:490-498` (the watched path `tests/tooling/unit/test_guard_makers.py`);
    the other moved files.
  - Reuse: `git mv`; the design's table.
  - Design: D1, D3.
  - Signatures: none new.
  - Red: not applicable (a move); the watched-path test fails until group 3.
  - Run: `uv run pytest tests/tooling/unit -q --tb=line -rf --ignore=tests/tooling/unit/team
    --ignore=tests/tooling/unit/qa --ignore=tests/tooling/unit/notify`.
- [x] 1.5 Run E: tooling folders. First `git mv tests/unit/qa/test_sandbox.py
  tests/shared/unit/test_sandbox.py`; then `git mv` the folders `team/`, `qa/` and `notify/` into
  `tests/tooling/unit/`; fix the paths inside them (as run D) and the `parents[n]` uses of the
  table; write the suite_times tests at the new rule (D4).
  - Tests: `tests/tooling/unit/team/test_suite_times.py` (the four examples of D4 and a
    parametrized id); the other moved files.
  - Reuse: the helpers in the existing `test_suite_times.py`.
  - Design: D1, D3, D4.
  - Signatures: `suite_times.layer_of(test: str) -> str`; `suite_times.area_of(test: str) -> str`.
  - Red: the new-rule suite_times tests fail until group 2.
  - Run: `uv run pytest tests/tooling/unit/team tests/tooling/unit/qa tests/tooling/unit/notify
    -q --tb=line -rf`.
- [x] 1.6 Run F: records, shared and the root conftest. `git mv` the 8 records files into
  `tests/records/unit/` and the 6 loose shared files into `tests/shared/unit/`; remove `tests/unit/conftest.py` and add the
  `utc_time_zone` fixture to `tests/conftest.py` (D1); fix the paths inside the files it moves:
  `test_coverage_gate.py` NARROWED words (lines 299-301), `test_team_profile.py:316-323` (the new
  paths of the profile's required test paths), and the `parents[n]` uses of the table.
  - Tests: the moved files; `tests/conftest.py`.
  - Reuse: `git mv`; the old `tests/unit/conftest.py` fixture body.
  - Design: D1, D3.
  - Signatures: `utc_time_zone(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch)
    -> Iterator[None]`.
  - Red: the profile path tests fail until group 3; traceability fails until group 2.
  - Run: `uv run pytest tests/records tests/shared -q --tb=line -rf`.

## 2. The paths in the scripts and the build files (devops engineer)

- [x] 2.1 Code (devops engineer, `tdd-red-green`): the path references and the new suite_times
  rule; makes the features collect, traceability pass and 1.5's suite_times tests pass.
  - Tests: 1.3 (the features), 1.5 (`test_suite_times.py`) and `test_traceability.py` as moved.
  - Reuse: the existing `layer_of` and `area_of`; the test engineer's tests.
  - Design: D3 (devops lane), D4.
  - Signatures: `suite_times.layer_of(test: str) -> str`; `suite_times.area_of(test: str) -> str`.
  - Code: `pyproject.toml` (`bdd_features_base_dir`, marker texts if they name folders),
    `scripts/check_traceability.py`, `scripts/arch_lib/checks.py` (comment),
    `scripts/suite_times.py`.
  - Run: `uv run pytest tests/product/features tests/tooling/unit/team/test_suite_times.py
    tests/tooling/unit/test_traceability.py -q --tb=line -rf`, then `uv run python
    scripts/run_gates.py`.

## 3. The instruction files and the old-path check (Lead)

- [x] 3.1 The docs, rules, agents, commands and skill line of design.md D3's Lead lane:
  `docs/team/profile.md`, `STRUCTURE.md`, `README.md`, `.claude/rules/{testing,architecture,
  storage,adr}.md`, `.claude/agents/{software,test,devops}-engineer.md`,
  `.claude/commands/{stack,architect}.md`, `.claude/skills/team-retro/SKILL.md:52`. Makes the
  profile and structure-map tests pass.
  - Tests: `tests/records/unit/test_team_profile.py`, `test_structure_map.py`,
    `test_readme_tree.py` and `tests/tooling/unit/test_maker_lanes.py` at their new paths.
  - Reuse: none.
  - Design: D3 (Lead lane).
  - Signatures: none.
  - Run: `uv run pytest tests/records/unit tests/tooling/unit/test_maker_lanes.py -q --tb=line -rf`.
- [x] 3.2 The no-old-path check: no live instruction or config file (`.claude/`, `CLAUDE.md`,
  `docs/team/profile.md`, `docs/team/kpis.md`, `STRUCTURE.md`, `README.md`, `pyproject.toml`,
  `scripts/`, `tests/`) names `tests/unit`, `tests/features` or `tests/e2e` except as a sample in
  a test; report whether `.claude/settings.json` names a test path (no edit). Then the collected
  count equals the parent's plus the layout test's, and the full gate passes.
  - Tests: the whole suite.
  - Reuse: the counts recorded before the moves.
  - Design: D3, Test strategy.
  - Signatures: none.
  - Run: `uv run python scripts/run_gates.py`.

## 4. Fewer kernel runs and the stdout-only summary (test engineer run G)

- [x] 4.1 B-123 and B-126 in the runner's tests, as design.md D5 and D6 say. These tests pass on
  the current code by design: the Lead proves each reworked check by a mutation
  (`mutation-spot-check`). No maker code.
  - Tests: `tests/tooling/unit/team/test_run_notebooks_options.py` (one no-name run with a
    relative records folder and 2 copies of `ok`, shared by both tests),
    `test_run_notebooks_passing.py` (the second run names `ok.ipynb`, serving the byte comparison
    and the extension tests), `test_run_notebooks_kernel.py` (one call with `font-cache-mixed`
    and `interpreter`, shared by both tests); `test_run_notebooks_dead_kernel.py`, `_stderr.py`,
    `_timeout.py` and `tests/tooling/unit/test_notebooks.py` unchanged; the shared run in a
    module-scope fixture; `tests/support/notebook_runs.py` `run_main` returns stdout only.
  - Reuse: `tests/support/notebook_runs.py`; `tests/fixtures/notebooks`.
  - Design: D5, D6.
  - Signatures: `notebook_runs.run_main(argv: list[str]) -> tuple[int, str]`.
  - Run: `uv run pytest tests/tooling/unit/team -k run_notebooks -q --tb=line -rf`.
- [x] 4.2 The Lead measures the notebook runs (14 or fewer, from 16), the serial seconds of the
  kernel tests and the gate's pytest median of 3 runs against the parent, and reports both at G2.
