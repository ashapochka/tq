# Tasks

Backlog items: B-45. Three test-engineer runs, in order: run A (group 1), run B (group 2), run
C (group 3). The Lead makes groups 1 and 3 green; the devops engineer makes group 2 green.

Order: group 1 moves the files and edits the map, the guard and the core files' citations;
group 2 points the scripts' two homes at the new folders (ADR-38 rule 5). Groups 1 and 2 are
merged for green (`change-lifecycle`, BUILD step 3): group 1's green run passes when its red
tests pass and every gate passes except tests that read a moved run record through a script's
old default, each named at that run and red until group 2's green; group 2's green run passes
every gate with no exception.

## 1. The move, the map, the guard and the docs (design D1, D2, D5)

- [x] 1.1 Run A: the test engineer writes the tests.
  - Tests: `tests/records/unit/test_team_docs.py` (lines 23, 285, 290, 372-374);
    `tests/shared/unit/test_team_docs_shared.py` (13, 18);
    `tests/tooling/unit/test_guard_draft.py` (39-40, 51-52, 78-79, 168);
    `tests/shared/unit/test_configuration_copies.py` (35);
    `tests/records/unit/test_structure_map.py` (18-23, 50-52, 80, the sample map);
    `tests/shared/unit/test_structure_map_shared.py` (the `records/` container; the
    `run records`, `retros covered` and `retro material` keys and their table rows; no run
    record left in the `team folder`).
  - Reuse: the samples and helpers of those files; `structure_checks.CONTAINERS`
    (`tests/support/structure_checks.py:13`) gains `"records"`.
  - Design: D1, D2, D5.
  - Signatures: none new.
  - Red: the tests fail on the current `docs/team/` paths and the map without `records/`.
  - Run: `uv run pytest tests/records/unit/test_team_docs.py
    tests/shared/unit/test_team_docs_shared.py tests/tooling/unit/test_guard_draft.py
    tests/shared/unit/test_configuration_copies.py tests/records/unit/test_structure_map.py
    tests/shared/unit/test_structure_map_shared.py -q --tb=line -rf`.
- [x] 1.2 The Lead makes 1.1 green: the `git mv` of D1; `STRUCTURE.md` (D2: the `records/`
  entries and their keys, the Kinds of record paths); `scripts/guard_draft.py`;
  `notebooks/README.md`; the citations and adapter paths of D5; the lessons record's
  `applied in` paths.
  - Tests: those of 1.1.
  - Design: D1, D2, D5.
  - Run: the command of 1.1, then `uv run python scripts/run_gates.py --changed` (the merged
    rule above).

## 2. The two homes and the scripts (design D3, D4)

- [x] 2.1 Run B: the test engineer writes the tests; the devops engineer (`tdd-red-green`)
  makes them green.
  - Tests: `tests/tooling/unit/team/test_records.py` (lines 30, 38, 52: the two homes,
    `carried_path`, the `TEAM_RECORDS` override, D6 e); `tests/tooling/unit/test_agent_costs.py`
    (the hidden paths from the two homes); `tests/tooling/unit/team/test_suite_times.py`
    (defaults and help text); `tests/tooling/unit/team/test_run_notebooks_options.py`
    (`--records` not given leaves `TEAM_RECORDS` out of the kernel's environment; given, it is
    checked and passed); `tests/tooling/unit/test_gate_sets.py` (`records/` selects the
    records area); `tests/tooling/unit/test_architecture_candidates.py` (the decisions scan
    covers both homes).
  - Reuse: the `tmp_path` folders and option helpers of those files; the test engineer names
    in its report the helpers it reused.
  - Design: D3, D4.
  - Signatures: `records.RUN_RECORDS: Path`; `records.CARRIED_RECORDS: Path`;
    `records.default_records() -> Path`; `records.default_carried() -> Path`;
    `records.carried_path(name: str) -> Path`; `run_notebooks.main(argv: list[str] | None =
    None) -> int` with `--records` default `None`.
  - Red: the new tests fail (no `carried_path`, no `default_carried`, the old defaults, no
    `records/` prefix) before the code.
  - Code: `scripts/team_lib/records.py`, `scripts/agent_costs.py`, `scripts/suite_times.py`,
    `scripts/run_notebooks.py`, `scripts/arch_lib/decisions.py`, `scripts/gate_sets.py`, and
    the module docstrings of `scripts/team_lib/` that name `docs/team` for a run record.
  - Run: `uv run pytest tests/tooling/unit/team/test_records.py
    tests/tooling/unit/test_agent_costs.py tests/tooling/unit/team/test_suite_times.py
    tests/tooling/unit/team/test_run_notebooks_options.py tests/tooling/unit/test_gate_sets.py
    tests/tooling/unit/test_architecture_candidates.py -q --tb=line -rf`.
- [x] 2.2 The Lead updates `notebooks/team-analytics.ipynb` (the load cell reads `estimates.md`
  and `kpis.md` with `records.carried_path`), checks that it runs with the notebook runner
  into a scratch folder (the committed outputs stay the last retro's, ADR-33), and updates
  the profile's notebook-runner line (D4).
  - Tests: `tests/tooling/unit/test_notebooks.py` and those of 2.1.
  - Design: D4.
  - Run: `uv run pytest tests/tooling/unit/test_notebooks.py -q --tb=line -rf`, then
    `uv run python scripts/run_gates.py --changed`.

## 3. The core check (design D6, D7)

- [x] 3.1 Run C: the test engineer writes the core checks.
  - Tests: `tests/support/map_key_checks.py` (`core_files`, `path_checked`,
    `core_path_problems`); `tests/shared/unit/test_structure_map_shared.py` (FT-3, D6 b and
    FT-4 on the real repository; its hand-written `core_files()` goes);
    `tests/records/unit/test_team_profile.py` (its hand-written `core_files()` and its
    real-repository term check go) and a new `tests/shared/unit/test_team_profile_shared.py`
    (the term check over `core_files`); `tests/tooling/unit/team/test_structure_keys.py`
    (samples of D6 b and of FT-4's literal check); the harvest-into-an-empty-folder test
    (D6 d) in `tests/tooling/unit/test_agent_costs.py`.
  - Reuse: the term check of `tests/records/unit/test_team_profile.py`, `map_keys`, and the
    samples of `test_structure_keys.py`.
  - Design: D6.
  - Signatures: `map_key_checks.core_files(keys: dict[str, tuple[str, ...]], root: Path) ->
    list[Path]`; `map_key_checks.path_checked(keys: dict[str, tuple[str, ...]], root: Path) ->
    list[Path]`; `map_key_checks.core_path_problems(text: str, name: str, keys: dict[str,
    tuple[str, ...]]) -> list[str]` (D6 b's message).
  - Red: FT-3 fails (no `team core` key); D6 b fails on the core files D6 lists; the samples
    fail before the checks exist; D6 d may pass at once (a guard test, `--passing`).
  - Run: `uv run pytest tests/shared/unit/test_structure_map_shared.py
    tests/shared/unit/test_team_profile_shared.py tests/tooling/unit/team/test_structure_keys.py
    tests/tooling/unit/test_agent_costs.py tests/records/unit/test_team_profile.py
    -q --tb=line -rf`.
- [x] 3.2 The Lead makes 3.1 green: the `team core`, `lessons record` and `OpenSpec
  configuration` keys (D2); the core files' fixes citing keys (D6 b); QS-15's measure text in
  `docs/architecture/drivers.md`; ADR-38's amendment lines in ADR-17, ADR-20 and ADR-37.
  - Tests: those of 3.1.
  - Design: D6, D7.
  - Run: the command of 3.1, then `uv run python scripts/run_gates.py --changed`.

## 4. The map names the two folders (design D3, D4; amended at G2)

- [x] 4.1 The test engineer writes the tests; the devops engineer (`tdd-red-green`) makes them
  green.
  - Tests: `tests/tooling/unit/team/test_records.py` (`map_folder` on a sample map in
    `tmp_path`: the folder without its `/`; each of the four `ValueError` messages of D3;
    `default_records()` and `default_carried()` on the real map; the constants' tests go);
    `tests/shared/unit/test_structure_map_shared.py` (FT-4 without the constants);
    `tests/shared/unit/test_arch_docs_shared.py` (both folders through `map_folder`);
    `tests/tooling/unit/team/test_repo_map.py` (`read_keys`); after the reviews,
    `tests/tooling/unit/test_agent_costs.py`, `tests/tooling/unit/team/test_suite_times.py`,
    `tests/tooling/unit/team/test_run_notebooks_options.py`,
    `tests/tooling/unit/test_architecture_candidates.py` and
    `tests/tooling/unit/test_gate_sets.py`.
  - Reuse: the sample maps of `tests/tooling/unit/team/test_structure_keys.py` and the
    `watched_paths` tests.
  - Design: D3, D4.
  - Signatures: `records.RUN_RECORDS_KEY: str`; `records.CARRIED_RECORDS_KEY: str`;
    `records.map_folder(key: str, map_path: Path | None = None) -> Path`;
    `repo_map.read_keys(path: Path = MAP_PATH) -> dict[str, tuple[str, ...]]`.
  - Red: the new tests fail (no `map_folder`, no `read_keys`) before the code.
  - Code: `scripts/team_lib/records.py`, `scripts/team_lib/repo_map.py`,
    `scripts/arch_lib/decisions.py`, `scripts/suite_times.py`, `scripts/run_notebooks.py`;
    after the reviews, `scripts/agent_costs.py`, `scripts/agent_args.py`,
    `scripts/agent_kpis.py`, `scripts/architecture_candidates.py` and `scripts/gate_sets.py`.
  - Run: `uv run pytest tests/tooling/unit/team/test_records.py
    tests/shared/unit/test_structure_map_shared.py tests/shared/unit/test_arch_docs_shared.py
    tests/tooling/unit/team/test_repo_map.py -q --tb=line -rf`.
