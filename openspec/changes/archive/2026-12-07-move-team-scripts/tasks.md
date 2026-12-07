# Tasks

Backlog items: B-139. Five test-engineer runs, in order: A1 and A2 (group 1), B (group 2), C1
(group 3), C2 (group 4). The devops engineer makes groups 1 and 3 green; the Lead makes group 2
green.

Order: group 1 moves the scripts and the tests and sets the import roots; group 2 points the map,
the guards, the hook and the docs at the new folders; group 3 cuts the core from the adapter;
group 4 adds QS-15's checks over the code.

Merged for green (`change-lifecycle`, BUILD step 3):
- Groups 1 and 2: group 1's green run passes every gate except the tests that read the map or the
  settings for the moved paths (`tests/shared/unit/test_structure_map_shared.py`,
  `test_claude_settings.py`, `test_team_docs_shared.py` where they name `scripts/team/`) and
  FT-A's real-tree test (red until group 3), each named at that run; group 2's green passes
  every gate except FT-A's real-tree test.
- Groups 3 and 4: group 4 needs no maker (tests only; its real-repository tests are red until
  group 3 and pass with it), so its green is group 3's, which passes every gate with no
  exception.

## 1. The move and the import roots (design D1, D2, D3 ops lane, D5)

- [x] 1.1 Run A1 (one run, a mechanical migration): the test engineer moves the tests, helpers
  and fixtures of design D5 with `git mv` and updates their imports and fixture paths; the
  mixed files are split as D5 says.
  - Tests: under `tests/team/unit/`: `test_analysis.py`, `test_kpi_records.py`, `test_kpis.py`,
    `test_lead_measures.py`, `test_markdown.py`, `test_repo_map.py`, `test_team_charts.py`,
    `test_team_times.py`, `test_time_analysis.py`, `test_records.py`, `test_work_records.py`,
    `test_agent_costs.py` and the six `test_run_notebooks*.py` files (plus the three
    `_shared` files split out under `tests/shared/unit/`: `test_records_shared.py`,
    `test_agent_costs_shared.py`, `test_run_notebooks_shared.py`).
  - Reuse: the files' own samples and helpers; `tests/team/team_support/notebook_runs.py` and
    `transcript_files.py` (moved from `tests/support/`), `tests/team/fixtures/team-records/`
    and `tests/team/fixtures/notebooks/` (moved from `tests/fixtures/`).
  - Design: D5.
  - Signatures: none new.
  - Red: the moved tests cannot import their modules until the scripts move and the roots are
    set (1.3).
  - Also: the nine notifier tests of `tests/tooling/unit/notify/` to `tests/team/unit/`, with
    `notify_env.py`, `fake_http.py` and `notifier_files.py` moved to `tests/team/team_support/`
    and a copy of `fake_powershell.py` there (the original stays for the product);
    `test_no_secrets.py` imports `team_support.notifier_files`; the heartbeat test's `tq`-import
    check deleted and the watchdog source test moved to
    `tests/shared/unit/test_notify_sources_shared.py` (design D5). `test_notebooks.py` stays in
    `tests/tooling/unit/` and imports `team_support.notebook_runs`.
  - Run: `uv run pytest tests/team -q --tb=line -rf`.
- [x] 1.2 Run A2: the test engineer writes the group's new and changed tests.
  - Tests: `tests/tooling/unit/test_gate_sets.py` (the `team` area: the prefixes, "tooling brings
    team", the five coverage options, the area folders); `tests/shared/unit/test_test_layout.py`
    (area `team` is known; `tests/team/team_support/` and `fixtures/` hold no test file);
    `tests/shared/unit/test_test_areas.py` (FT-A and FT-B: the rule for `tests/team`, both roots'
    modules in `script_modules`, no shared stem or standard-library name; samples first);
    `tests/shared/unit/test_lane_ops_shared.py` (the check inputs name `scripts/team/team_lib/`);
    `tests/shared/unit/test_maker_lanes_shared.py` (the guard's `CORE_ROOT` and the lane roots equal
    the map); `tests/tooling/unit/test_flow.py` (the cost command literal);
    `tests/tooling/unit/test_core_path.py` (new: D2's `sys.path` test).
  - Reuse: the samples and helpers of those files; `tmp_path` trees.
  - Design: D2, D3, D5, D7 (FT-A, FT-B).
  - Signatures: `core_path.CORE_ROOT: str`; `core_path.REPOSITORY: Path`;
    `gate_sets.coverage_options(areas: frozenset[str]) -> tuple[str, ...]`;
    `gate_sets.TEAM_PREFIXES: tuple[str, ...]`; `guard_moves.CORE_ROOT: str`;
    `lane_ops.CHECK_INPUTS` (names).
  - Red: no `core_path`, no `team` area, the old check inputs and cost literal; the moved
    scripts' paths do not exist yet.
  - Run: `uv run pytest tests/tooling/unit/test_gate_sets.py
    tests/shared/unit/test_test_layout.py tests/shared/unit/test_test_areas.py
    tests/shared/unit/test_lane_ops_shared.py tests/shared/unit/test_maker_lanes_shared.py
    tests/tooling/unit/test_flow.py tests/tooling/unit/test_core_path.py -q --tb=line -rf`.
- [x] 1.3 The devops engineer (`tdd-red-green`) makes 1.1 and 1.2 green: the `git mv` of D1,
  `pyproject.toml` (D2's three values), `scripts/core_path.py`, the bootstrap line in the five
  entry scripts (four at G1; `qa_run.py` added during apply), `scripts/gate_sets.py`, `scripts/flow.py` (`COSTS`), `scripts/lane_ops.py`
  (`CHECK_INPUTS`). It confirms H1 to H3 in the first green run and reports each result.
  - Tests: those of 1.1 and 1.2.
  - Design: D1, D2, D3, D5.
  - Code: `scripts/team_lib/`, `scripts/notify.py`, `scripts/notify_lib/`,
    `scripts/agent_costs.py`, `scripts/agent_args.py`, `scripts/agent_kpis.py`,
    `scripts/run_notebooks.py`, `scripts/team_charts.py`, `scripts/review_notebook.py` (moved),
    `scripts/core_path.py`, `scripts/gate_sets.py`, `scripts/flow.py`, `scripts/lane_ops.py`,
    `scripts/architecture_candidates.py`, `scripts/suite_times.py`, `scripts/review_diff.py`,
    `pyproject.toml` (a build file, in the devops engineer's lane, ADR-31).
  - Run: the commands of 1.1 and 1.2, then `uv run python scripts/run_gates.py --changed`
    (the merged rule above).

## 2. The map, the guards, the hook and the docs (design D3 Lead lane, D4)

- [x] 2.1 Run B: the test engineer writes the tests.
  - Tests: `tests/shared/unit/test_structure_map_shared.py` (the `scripts/team/` and
    `tests/team/` entries, the `team scripts` key and its table row, FT-C);
    `tests/shared/unit/test_claude_settings.py` (FT-G, with a sample hook naming a missing
    script); `tests/tooling/unit/test_guard_draft.py` (the cost command at `scripts/team/`);
    `tests/tooling/unit/test_guard_makers.py` (the move guard refuses a shadowing target under
    `scripts/team/`, standard-library stem and script stem); `tests/shared/unit/test_team_profile_shared.py`
    only if the profile check needs it (the test engineer says so in its report).
  - Reuse: the samples and helpers of those files; `map_key_checks`, `settings` helpers of
    `test_claude_settings.py`.
  - Design: D3, D4, D7 (FT-B guard, FT-C, FT-G).
  - Signatures: `guard_moves.CORE_ROOT: str`;
    `guard_moves.shadows_standard_library(target: Path, project: Path) -> bool` and
    `guard_moves.shadows_a_script(target: Path, project: Path) -> bool` (both roots).
  - Red: the map has no `scripts/team/` entry; the hook names `scripts/notify.py`, which no longer
    exists after group 1; the guard knows one root.
  - Run: `uv run pytest tests/shared/unit/test_structure_map_shared.py
    tests/shared/unit/test_claude_settings.py tests/tooling/unit/test_guard_draft.py
    tests/tooling/unit/test_guard_makers.py tests/shared/unit/test_team_profile_shared.py
    -q --tb=line -rf`.
- [x] 2.2 The Lead makes 2.1 green: `STRUCTURE.md` (D4); `scripts/guard_moves.py`,
  `scripts/guard_draft.py` (D3); `.claude/settings.json` (the hook command, the user authorized
  it); `.claude/commands/deliver.md`; `openspec/config.yaml`; `CLAUDE.md`; the profile (Scripts
  lines, Test layers); `.claude/rules/testing.md`; `notebooks/README.md`;
  `docs/architecture/drivers.md` (QS-15's measure); the amendment lines in ADR-17, ADR-36,
  ADR-37 and ADR-38.
  - Tests: those of 2.1.
  - Design: D3, D4.
  - Run: the command of 2.1, then `uv run python scripts/run_gates.py --changed`.
- [x] 2.3 The Lead updates `notebooks/team-analytics.ipynb` (the first cell inserts
  `scripts/team`), checks that it runs with the notebook runner into a scratch folder (the
  committed outputs stay the last retro's, ADR-33).
  - Tests: `tests/tooling/unit/test_notebooks.py` and the moved run-notebooks tests.
  - Design: D2, D4.
  - Run: `uv run pytest tests/tooling/unit/test_notebooks.py -q --tb=line -rf`, then
    `uv run python scripts/run_gates.py --changed`.

## 3. The core cut from the adapter (design D6)

- [x] 3.1 Run C1: the test engineer writes the unit tests in `tests/team/unit/`.
  - Tests: `test_defect_log.py` (the grammar, moved from the `qa_lib` tests: the `### D-nn title`
    heading, the `- key: value` fields); `test_kinds.py` (new: `script_names` on a sample profile,
    `kind_rules` and `kind_of` for each kind with the profile's names, the old command forms, a
    command that only mentions a script has no kind); `test_harvest_rules.py` (new: a profile
    missing a label prints the exact warning once on standard error and the harvest goes on; the
    kind of that label is unmatched); `test_repo_map.py` (`repository_root` finds the nearest
    ancestor, the start itself, and raises with its text); `test_records.py` (`map_path`: the four
    `ValueError` texts, `repository()`, the defaults); `test_agent_args.py` (new: `hidden_paths`
    takes `defect-log`, `plan` and `profile` from map keys on a sample map);
    `test_run_notebooks_options.py` (the default folder from `map_path("notebooks")`);
    `test_kpi_outliers.py` (a test id's first part is dropped, whatever it is, and a path with no
    `/` is kept).
  - Reuse: the sample maps of `test_repo_map.py`; the sample profile and transcript helpers of
    `tests/team/team_support/transcript_files.py`.
  - Design: D6.
  - Signatures: those listed under D6 in the design: `defect_log.parse_defects`,
    `kinds.script_names`, `kinds.kind_rules`, `kinds.missing_labels`, `kinds.kind_of(command: str,
    rules: Rules)`, `times.lead_calls(file, rules)`, `harvest.read_rules(profile: Path) -> Rules`,
    `repo_map.repository_root(start: Path) -> Path`, `records.repository() -> Path`,
    `records.map_path(key: str, map_file: Path | None = None) -> Path`.
  - Red: none of these names exists; `kind_of` takes one argument.
  - Run: `uv run pytest tests/team/unit/test_defect_log.py tests/team/unit/test_kinds.py
    tests/team/unit/test_harvest_rules.py tests/team/unit/test_repo_map.py
    tests/team/unit/test_records.py tests/team/unit/test_agent_args.py
    tests/team/unit/test_run_notebooks_options.py tests/team/unit/test_kpi_outliers.py
    -q --tb=line -rf`.
- [x] 3.2 The devops engineer (`tdd-red-green`) makes 3.1 green and the real-repository tests of
  group 4 pass.
  - Tests: those of 3.1 and 4.1.
  - Design: D6.
  - Code: `scripts/team/team_lib/defect_log.py` (new), `scripts/qa_lib/defects.py`,
    `scripts/team/agent_kpis.py`, `scripts/team/team_lib/kinds.py`, `times.py`, `harvest.py`,
    `records.py`, `repo_map.py`, `kpi_outliers.py`, `kpi_records.py` (docstring),
    `scripts/team/agent_costs.py`, `agent_args.py`, `run_notebooks.py`, and each other file the
    literal scan of 4.1 flags (docstrings and comments).
  - Run: the commands of 3.1 and 4.1, then `uv run python scripts/run_gates.py` (the full gate).

## 4. QS-15's checks over the code (design D7)

- [x] 4.1 Run C2: the test engineer writes the checks and their samples; no maker follows
  (merged into 3.2's green).
  - Tests: `tests/support/map_key_checks.py` (`core_files` takes `*.py`; `code_path_problems`) and
    `tests/support/profile_checks.py` (`project_terms` leaves out a script under a `team core`
    entry); `tests/shared/unit/test_structure_map_shared.py` (FT-D); `tests/shared/unit/test_team_profile_shared.py`
    (FT-E and FT-F with their samples); `tests/tooling/unit/team/test_structure_keys.py`
    (samples of `core_files`, `code_path_problems` and the exemptions). Per test, with today's
    scripts: the sample tests pass once the helpers exist; FT-D, FT-E and FT-F's real-repository
    tests are red until 3.2 (adapter literals, `kinds.py` names the project's scripts, no label is
    read).
  - Reuse: `map_key_checks`, `profile_checks`, the samples of `test_structure_keys.py`.
  - Design: D7.
  - Signatures: `map_key_checks.core_files(keys: dict[str, tuple[str, ...]], root: Path) ->
    list[Path]`; `map_key_checks.code_path_problems(source: str, name: str, keys: dict[str,
    tuple[str, ...]]) -> list[str]`; `profile_checks.project_terms(text: str, keys:
    dict[str, tuple[str, ...]] | None = None) -> set[str]`.
  - Red: as stated per test above.
  - Run: `uv run pytest tests/shared/unit/test_structure_map_shared.py
    tests/shared/unit/test_team_profile_shared.py tests/tooling/unit/team/test_structure_keys.py
    -q --tb=line -rf`.
