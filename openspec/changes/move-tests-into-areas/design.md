# Design

## Interview

The interview of the user, 2026-12-04, at split-test-sets' PROPOSE:

1. **Layout:** top-level area folders: `tests/product/{unit,features,e2e}`,
   `tests/tooling/unit`, `tests/records/unit`, `tests/shared/unit`. Not area folders inside
   `tests/unit` only.
2. **Scope of the sets** (for split-test-sets, not this change): the makers' gate runs and the
   `green` task both run only the sets their changed files select; a full gate at VERIFY and in
   `fixes`; ADR-26 rule 2 amended in split-test-sets.
3. **Cut:** two changes. This one (the move, the path references, B-123, B-126), then
   split-test-sets (the selector, the set runs, the ADR-26 amendment, B-98).

## Context

- ADR-26 (`docs/architecture/decisions/26-parallel-full-gate.md`) runs the suite in parallel
  workers with `--dist=loadfile` and names the area folders in decision 3. Every gate run is
  full today.
- The layer markers come from the folder names `unit`, `features` and `e2e` in a test's path
  (`tests/conftest.py`); that rule does not change.
- About 155 files move and about 45 are edited. The move is mechanical (`git mv`); the risk is a
  file that is moved and no longer collected, or a path left behind (Risks).
- B-123 and B-126 rework the runner's kernel tests (`tests/unit/team/test_run_notebooks*.py`),
  which move in this change, so they ride along (the user's cut).

## Decisions

### D1 Layout

Area = what the test exercises: product is `src/tq`; tooling is `scripts/`; records are the
team's and the project's documents; shared is a test that reads two areas or the whole
repository and will run with every set. Layer folders stay the layer marker source.

- `tests/product/unit/`: the folders `cli/`, `domain/` (with `due/`), `service/` and `storage/`
  moved whole from `tests/unit/`, except `storage/test_old_database.py`; and the 13 loose
  product files: test_render_version, test_cli_command_line_rules, test_package,
  test_cli_failures, test_cli, test_service, test_cli_lifecycle, test_render_messages,
  test_render, test_cli_hints, test_new_task, test_cli_purge, test_cli_dash_words. The storage
  tests that import `qa_lib.old_database` stay in product (split-test-sets maps that module to
  the product set, B-98).
- `tests/product/features/`: all 14 modules and 15 `.feature` files.
- `tests/product/e2e/`: all 8 modules and `tests/e2e/conftest.py`.
- `tests/tooling/unit/`: the folders `team/`, `qa/` (without `test_sandbox.py`) and `notify/`
  moved whole, and the 21 loose tooling files: test_agent_costs, test_architecture_candidates,
  test_claude_guard, test_claude_settings, test_flow, test_flow_red, test_guard_draft,
  test_guard_makers, test_guard_ops, test_guard_search, test_lane_fingerprint, test_lane_ops,
  test_maker_commands, test_maker_lanes, test_notebooks, test_qa_files, test_review_diff,
  test_run_gates, test_work_records, test_spec_review_candidates, test_traceability.
- `tests/records/unit/`: test_backlog, test_arch_docs, test_plan, test_readme_tree,
  test_spec_review_records, test_structure_map, test_team_docs, test_team_profile.
- `tests/shared/unit/`: test_architecture, test_architecture_rules, test_configuration_copies,
  test_no_secrets, test_git_helper, test_coverage_gate, `storage/test_old_database.py` (B-98:
  the shared set), `qa/test_sandbox.py` (reads `tq.storage.schema` and `qa_lib`), and the new
  layout test (D2). The two files from `storage/` and `qa/` lie directly in `tests/shared/unit/`.
  The run that owns their old folder moves them first (run B `test_old_database.py`, run E
  `test_sandbox.py`), then the rest of that folder, so no two runs touch one folder.
- Unchanged in place: `tests/conftest.py` (edited, below), `tests/support/`, `tests/fixtures/`.
- Files move with `git mv`, so history follows (the maker guard allows `git mv <src> <dst>`
  with no options and no glob, so a folder or a file at a time). No basename changes.
- `git mv` needs the destination's parent folder to exist, and a maker may not create a
  folder. Before the moving runs the Lead creates the six empty destination folders
  (`tests/product/unit`, `tests/product/features`, `tests/product/e2e`, `tests/tooling/unit`,
  `tests/records/unit`, `tests/shared/unit`): an empty folder holds no file, so no lane's
  content changes. The moving runs work in parallel; git takes a lock on its index for each
  `git mv`, so a run that meets `index.lock: File exists` runs the same command again.
- A moved folder may leave its old folder behind holding only `__pycache__`; that is not a test
  and is ignored (D2).
- Corrected during apply: git sees 15 files as a delete and a new file, not a rename, because
  their edit is large for their size: the 13 one-line-docstring feature modules and the reworked
  kernel tests (`test_run_notebooks_kernel.py`, `_options.py`). `git log --follow`
  does not trace them; `git log -- <old path>` does.

**The time-zone fixture.** `tests/unit/conftest.py` (the autouse `utc_time_zone`) is removed. The
fixture moves into `tests/conftest.py` and sets `TZ=UTC` only for a test whose layer folder
(`tests/<area>/<layer>/`, the second part below `tests/`) is `unit`, the same rule as the layer
markers (corrected during apply, review F-03: both read the path relative to `tests/`, so a folder
named `unit` above the checkout cannot misfire), so a features or e2e test sees the machine's
zone as before. Signature:
`utc_time_zone(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]`
(autouse). Behaviour: when the test's layer folder is `unit`, `monkeypatch.setenv("TZ", "UTC")`
and `time.tzset()` as the old fixture did (the test engineer copies the old body unchanged
besides the path condition); it then yields; the teardown is the old one.

### D2 The layout fitness test

`tests/shared/unit/test_test_layout.py` (new). It walks `tests/` (the folder of
`Path(__file__).resolve().parents[2]`) and checks:

- every `test_*.py` and `*.feature` under `tests/`, outside `tests/support` and `tests/fixtures`,
  lies at `tests/<area>/<layer>/...` with `<area>` in `product`, `tooling`, `records`, `shared`
  and `<layer>` in `unit`, `features`, `e2e`;
- `features` and `e2e` appear only under `product`;
- no `test_*.py`, `*.feature` or `conftest.py` lies under `tests/unit`, `tests/features` or
  `tests/e2e` (a leftover `__pycache__` folder does not count);
- a `conftest.py` exists only at `tests/conftest.py` and `tests/product/e2e/conftest.py`.

Each check is one test with a clear failure message listing the offending paths. It is written
first (task 1.1) and is red while the files sit in the old folders. One check also proves the
walker finds a stray: a test on a sample tree built under `tmp_path` that holds a file in the
wrong place, so the check cannot pass by finding nothing (the walker's function takes the
`tests` folder as a parameter).

Signatures (local helpers of the test file):
`stray_tests(tests: Path) -> list[Path]`: the test and feature files outside the allowed layout;
`old_layer_files(tests: Path) -> list[Path]`: the `test_*.py`, `*.feature` and `conftest.py`
files under the folders `unit`, `features` and `e2e` directly under `tests`;
`stray_conftests(tests: Path) -> list[Path]`: the `conftest.py` files other than the two known.

### D3 The paths that name test folders

Each is updated to the new path, nothing else.

**Devops lane** (group 2):

- `pyproject.toml:70`: `bdd_features_base_dir = "tests/product/features"`; the marker texts at
  lines 65-69 if they name folders (the devops engineer reads them and changes only a folder
  name).
- `scripts/check_traceability.py:70`: the glob reads `tests/product/features/` only; a feature file elsewhere (for example under `tests/fixtures/`) is not a twin (corrected during apply, review F-04; its test builds the sample tree there).
- `scripts/arch_lib/checks.py:14`: a comment.
- `scripts/suite_times.py`: `layer_of` and `area_of` (D4).

**Test lane** (each moving run edits the paths inside the files it moves; the records and shared
run does the rest):

- `test_coverage_gate.py` NARROWED words (lines 299-301): `tests/product` and
  `-qotestpaths=tests/product` in place of `tests/unit`.
- `test_flow.py:490-498`: the watched path is `tests/tooling/unit/test_guard_makers.py`.
- `test_team_profile.py:316-323`: the new paths of the profile's required test paths.
- Sample paths in `test_guard_makers.py`, `test_lane_fingerprint.py`, `test_claude_guard.py`,
  `test_guard_ops.py`, `test_maker_commands.py`, `test_traceability.py:27`,
  `qa/test_selection.py:70`, `test_architecture_candidates.py:252`, `test_flow_red.py`,
  `team/test_time_analysis.py`, `team/test_kpis.py`, `team/test_team_times.py`: they may stay as
  samples where the test does not depend on the real layout. The test engineer changes a path
  only when the test fails or reads the real tree; where it cannot tell, it keeps the sample and
  names the file in its report.
- The 14 feature modules' docstrings name their folder: updated.
- `tests/support/notebook_runs.py` `FIXTURES`: `parents[1]` is `tests/` and still points at
  `tests/fixtures/notebooks`: unchanged (checked).
- Every `Path(__file__).parents[n]` in a moved file gets one more level, because each moved file
  lies one folder deeper. The table lists them all (the `tests/support` files and
  `tests/fixtures` do not move, so theirs stay).

| File (old path, new area) | Line | Now | After |
|---|---|---|---|
| `tests/e2e/conftest.py` (product) | 10 | `parents[2]` | `parents[3]` |
| `tests/unit/test_backlog.py` (records) | 18 | `parents[2]` | `parents[3]` |
| `tests/unit/test_coverage_gate.py` (shared) | 18 | `parents[2]` | `parents[3]` |
| `tests/unit/notify/test_notify_watchdog.py` (tooling) | 16 | `parents[3]` | `parents[4]` |
| `tests/unit/test_lane_fingerprint.py` (tooling) | 26 | `parents[2]` | `parents[3]` |
| `tests/unit/test_plan.py` (records) | 13 | `parents[2]` | `parents[3]` |
| `tests/unit/test_agent_costs.py` (tooling) | 302 | `parents[2]` | `parents[3]` |
| `tests/unit/test_review_diff.py` (tooling) | 25 | `parents[2]` | `parents[3]` |
| `tests/unit/test_spec_review_records.py` (records) | 15 | `parents[2]` | `parents[3]` |
| `tests/unit/test_spec_review_candidates.py` (tooling) | 8 | `parents[2]` | `parents[3]` |
| `tests/unit/test_traceability.py` (tooling) | 9 | `parents[2]` | `parents[3]` |
| `tests/unit/test_arch_docs.py` (records) | 20 | `parents[2]` | `parents[3]` |
| `tests/unit/test_architecture_candidates.py` (tooling) | 18 | `parents[2]` | `parents[3]` |
| `tests/unit/qa/test_qa_run_cli.py` (tooling) | 17 | `parents[3]` | `parents[4]` |
| `tests/unit/qa/test_version_placeholder.py` (tooling) | 17 | `parents[3]` | `parents[4]` |
| `tests/unit/qa/test_fake_clock.py` (tooling) | 26 | `parents[3]` | `parents[4]` |
| `tests/unit/test_git_helper.py` (shared) | 14 | `parents[1]` (`tests/`) | `parents[2]` (still `tests/`) |
| `tests/unit/team/test_kpi_records.py` (tooling) | 191 | `parents[3]` | `parents[4]` |
| `tests/unit/team/test_records.py` (tooling) | 11 | `parents[3]` | `parents[4]` |
| `tests/unit/test_notebooks.py` (tooling) | 17 | `parents[2]` | `parents[3]` |
| `tests/unit/test_configuration_copies.py` (shared) | 24 | `parents[2]` | `parents[3]` |
| `tests/unit/test_qa_files.py` (tooling) | 33 | `parents[2]` | `parents[3]` |
| `tests/unit/test_readme_tree.py` (records) | 12 | `parents[2]` | `parents[3]` |
| `tests/unit/test_architecture.py` (shared) | 21 | `parents[2]` | `parents[3]` |
| `tests/unit/test_architecture_rules.py` (shared) | 22 | `parents[2]` | `parents[3]` |

Unchanged by the move: `tests/support/{hook_payloads,commit_hashes,team_files,notify_env}.py`
(`parents[2]`), `tests/support/notebook_runs.py` (`parents[1]`), `tests/support/crash_writer.py`
(`__file__` run as a script), `test_architecture.py:255` and `test_architecture_rules.py:1691`
(`SRC.parents[1]`, derived from `SRC`, so right once `SRC` is), `storage/test_configuration_file.py:312`
(`tq.__file__`), `tests/unit/test_guard_draft.py:64` (`guard_draft.__file__`), and the
`THIS_FILE` uses in `test_backlog.py:21` and `test_arch_docs.py:24` (compared by resolved path
or name; their scans of `src`, `tests` and `scripts` find the moved file the same way).
`test_qa_files.py` or other tests that read `tests/unit/...` text from the real tree are found
by the run's red failures, not listed here.

**Lead lane** (group 3; the guard scripts are untouched): `docs/team/profile.md` (the
architecture tests path, the kernel tests, the watched paths, the test layers), `STRUCTURE.md`'s
tests map, `README.md` (the pytest and markers section, the package tree, the architecture test
path), `.claude/rules/testing.md`, `architecture.md`, `storage.md`, `adr.md`,
`.claude/agents/{software,test,devops}-engineer.md` example paths, `.claude/commands/stack.md`
and `architect.md` (`uv run pytest tests/records/unit/test_arch_docs.py`),
`.claude/skills/team-retro/SKILL.md:52`; then a check that no live instruction or config file
(`.claude/`, `CLAUDE.md`, `docs/team/profile.md`, `docs/team/kpis.md`, `STRUCTURE.md`,
`README.md`, `pyproject.toml`, `scripts/`, `tests/`) names `tests/unit`, `tests/features` or
`tests/e2e` except as a sample in a test. Corrected during apply: the same check covers
`BACKLOG.md` (its format rules and open items); the lessons record's live `applied in` paths
are updated (ADR-20's fitness test requires each to exist); and the path pointers in the ADRs,
the risk register, the roster and `qa/README.md` are updated too (a file location only, never a
decision's meaning). Records of the past (archived changes, the retro log, the evidence text of
the lessons record, closed backlog items, the QA run and defect logs, the review reports, the
CSV ledgers) keep the old paths. `.claude/settings.json` names no test path.

### D4 `scripts/suite_times.py`

Test ids are now `tests/<area>/<layer>/...`.

- `layer_of(test: str) -> str`: returns the third path part: `tests/product/e2e/test_cli.py::t`
  gives `e2e`. (Today it returns the second part.)
- `area_of(test: str) -> str`: returns `<area>/` followed by today's rule applied to the path
  below the area (the path with the area part removed, `tests/<layer>/...`). Examples:
  `tests/tooling/unit/team/test_x.py::t` gives `tooling/unit/team`;
  `tests/product/features/test_add.py::t` gives `product/features/add`;
  `tests/product/e2e/test_cli.py::t` gives `product/e2e/test_cli`;
  `tests/shared/unit/test_two.py::t[a]` gives `shared/unit/test_two`.
- `docs/team/test-times.csv` is rewritten at the next retro, not here.
- `scripts/team_lib/kpi_outliers.py` `_test_cells` strips `tests/` and needs no change. If the
  devops engineer finds otherwise it says so in its report; the Lead decides.

The test engineer's suite_times tests (task 1.5) are written at the new rule and fail until
group 2.

### D5 B-123, fewer kernel runs (16 notebook runs today)

Each module makes at most one runner call that starts kernels, shared by its tests through a
module-scope fixture, except where a check needs its own run (dead_kernel's dying kernel,
timeout, passing's second-run byte comparison). Per file:

- `test_run_notebooks_options.py`: one run with no name, a relative records folder and 2 copies of
  `ok` serves both tests (3 to 2 runs).
- `test_run_notebooks_passing.py`: the second run names `ok.ipynb` and serves the byte comparison
  and the extension tests (3 to 2).
- `test_run_notebooks_kernel.py`: one call with `font-cache-mixed` and `interpreter`, shared by
  both tests (2 calls to 1; 2 runs).
- `test_run_notebooks_dead_kernel.py`, `_stderr.py`, `_timeout.py` and `test_run_notebooks.py`:
  unchanged.

Target: 14 notebook runs or fewer and fewer runner calls. The Lead measures the serial seconds of
the kernel tests and the gate's pytest median of 3 runs against the parent and reports both at G2.
The tests pass on the current code by design; the Lead proves each reworked check by a mutation.

### D6 B-126

`tests/support/notebook_runs.py` `run_main(argv: list[str]) -> tuple[int, str]` returns the exit
status and what `main` printed on stdout only, and no longer redirects stderr. The runner writes
nothing to its own stderr; anything there comes from a library or the kernel and stays in
pytest's capture, shown on a failure. The summary checks keep reading the last stdout line. The
source of the `-----` line was not found (no such text in the runner). If the test fails that way
again, B-126's trigger reopens it.

## Package tree

```
tests/
  conftest.py                  # changed: utc_time_zone moves here (unit-path tests only)
  support/  fixtures/          # unchanged
  product/
    unit/      cli/ domain/ (due/) service/ storage/ + 13 loose files
    features/  14 modules, 15 .feature files
    e2e/       8 modules, conftest.py
  tooling/
    unit/      team/ qa/ notify/ + 21 loose files
  records/
    unit/      8 files
  shared/
    unit/      storage/test_old_database.py, qa/test_sandbox.py, 6 loose files,
               test_test_layout.py (new)
```

No new abstraction: the layout test's three helpers are used once each by their tests and exist
only so that a sample tree can prove them. The tests are outside the product's layers; `src/tq/`
imports none of them.

## Signatures

- `tests/conftest.py`: `utc_time_zone(request: pytest.FixtureRequest, monkeypatch:
  pytest.MonkeyPatch) -> Iterator[None]` (autouse)
- `suite_times.layer_of(test: str) -> str`; `suite_times.area_of(test: str) -> str` (D4)
- `notebook_runs.run_main(argv: list[str]) -> tuple[int, str]` (D6)
- test_test_layout helpers: `stray_tests(tests: Path) -> list[Path]`,
  `old_layer_files(tests: Path) -> list[Path]`, `stray_conftests(tests: Path) -> list[Path]`

## Test strategy

- **Unit:** the layout test (D2); `tests/tooling/unit/team/test_suite_times.py` (moved from
  `tests/unit/team/`) at the new id rule (D4: the four
  examples, plus an id with a parametrized suffix); the kernel tests (D5, D6) at their new paths.
  Every moved test keeps its assertions: only paths inside the files change.
- **Behavior (Gherkin) and end-to-end:** moved only. The features' base dir
  (`bdd_features_base_dir`) moves with them, and traceability keeps matching every scenario to a
  test (`scripts/check_traceability.py`).
- **The suite does not shrink:** the Lead records `uv run pytest --collect-only -q` counts before
  the moves (the parent's count) and after the whole change: the count equals the parent's plus
  the layout test's tests. Coverage stays at the floor of 100% of branches of `src/` and
  `scripts/`.
- **Lint and types:** ruff (`--no-cache`) and mypy strict over `src/` and `scripts/`, as the gates
  say; a moved test file keeps its imports.
- **After the moves** (red until groups 2 and 3 are done, expected): the features do not collect
  (old base dir), traceability fails, the new-rule suite_times tests fail, the profile path tests
  fail. The layout test passes. The gate passes in full after groups 2 and 3.
- RK-17 (tests under parallel workers): a moved file keeps its `--dist=loadfile` grouping.

## Estimate

Size large. Cost $22-40, time 60-120 min from G1 to G2. Basis: delegate-lead-drafting ($26.40, 40
min, 40 files) and notebook-analytics ($36.72, 95 min, 70 files); the moves are mechanical
(`git mv`) but seven test-engineer runs (one layout test, five moves, one kernel-tests rework) and the Lead's doc edits. Drivers: 4 task groups; about
155 files moved and about 45 edited.

## Risks

- This change: a moved test is no longer collected and the suite shrinks without a failure;
  likelihood low, impact high; mitigated by the collected count before and after, the coverage
  floor and the layout test.
- This change: an instruction file still names an old test path and an agent runs a path that
  does not exist; likelihood medium, impact low; mitigated by the Lead's no-old-path check (D3).
- RK-17 (tests under parallel workers): unchanged; a moved file keeps its `--dist=loadfile`
  grouping.
