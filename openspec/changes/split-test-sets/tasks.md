# Tasks

Backlog item: B-98. Three test-engineer runs: A and B (the moves of group 1, one run per half of
the starting list, L-44; they run in parallel, their files are disjoint) and C (the tests of
groups 2 and 3). The devops engineer makes group 2 green; the Lead does group 3. Before the
moves the Lead records `uv run pytest --collect-only -q` (the count before). Group 1 comes
first; groups 2 and 3 follow.

## 1. The moves (design D1; test engineer runs A and B)

No maker: the Lead checks the collected counts and the full gate after the moves.

- [x] 1.1 Run A: move the tooling tests that read records (the starting list, `test_run_gates.py`
  to `test_agent_costs.py`, 8 files), then audit the files of `tests/tooling/` that neither
  run's list names against the area rule and report each addition (move it too). A file
  split gets `tests/shared/unit/<stem>_shared.py`; a whole-file move uses `git mv`.
  - Tests: `test_run_gates.py`, `test_flow.py`, `test_lane_ops.py`, `test_maker_lanes.py`,
    `test_maker_commands.py`, `test_claude_settings.py` (whole), `team/test_kpi_records.py`,
    `test_agent_costs.py`, and the new `tests/shared/unit/*_shared.py` they make.
  - Reuse: `git mv`; the helpers each split test needs, copied into its new file.
  - Design: D1.
  - Signatures: none new.
  - Red: not applicable (a move); the moved tests collect and pass at the new paths.
  - Run: `uv run pytest tests/shared tests/tooling -q --tb=line -rf --numprocesses=auto
    --dist=loadfile`.
- [x] 1.2 Run B: move `test_architecture_candidates.py`, `test_traceability.py`,
  `test_qa_files.py`, `qa/test_fake_clock.py`, `qa/test_version_placeholder.py` (whole),
  `test_readme_tree.py`, `test_arch_docs.py` and `test_team_profile.py` as far as they read two
  areas, then audit the other files of `tests/records/` and `tests/product/` against the area
  rule and report each addition (move it too). Also write
  `tests/shared/unit/test_test_areas.py` (new; ADR-36 decision 8, FT-8): by the syntax tree,
  no test under `tests/tooling` or `tests/records` imports `tq`; no test under `tests/product`
  or `tests/records` imports a script module except `qa_lib.old_database` from product; sample
  trees under `tmp_path` that break each part are found. Red: it passes on the real tree only
  after the moves; an offender it finds moves to `tests/shared` (the rule is not loosened).
  - Tests: the eight files above, the new `tests/shared/unit/*_shared.py` they make, and
    `tests/shared/unit/test_test_areas.py`.
  - Reuse: `git mv`; the `Path(__file__).parents[n]` of a new file under `tests/shared/unit/`
    is `parents[2]` for `tests/` (as the existing shared files do).
  - Design: D1.
  - Signatures: none new.
  - Red: not applicable (a move); the moved tests collect and pass at the new paths.
  - Run: `uv run pytest tests/shared tests/tooling tests/records tests/product/unit -q
    --tb=line -rf --numprocesses=auto --dist=loadfile`.

## 2. The selector, `--changed` and the workflow tasks (design D2 to D4, D6)

- [x] 2.1 Test engineer run C writes the tests; the devops engineer (`tdd-red-green`) makes
  them green.
  - Tests: `tests/tooling/unit/test_gate_sets.py` (new); `tests/tooling/unit/test_run_gates.py`,
    `tests/tooling/unit/test_flow.py` and `tests/shared/unit/test_coverage_gate.py` (edited).
  - Reuse: the fake gates (`ok`, `fail`, `py` helpers) and `run_gate`/`run_all` calls of
    `test_run_gates.py`; the `tmp_path` git repositories of `test_flow.py` and
    `test_review_diff.py` for `changed_paths`; the step-list assertions of `test_flow.py` for
    `green` and `verify`; the argv assertions of `test_coverage_gate.py`. The test engineer
    names in its report the helpers it reused.
  - Design: D2, D3, D4, D6.
  - Signatures: `gate_sets.AREAS: tuple[str, ...]`; `areas_for(path: str) -> frozenset[str]`;
    `select(paths: Iterable[str]) -> frozenset[str]`; `changed_paths(root: Path) -> list[str] | None` (corrected during VERIFY);
    `coverage_option(areas: frozenset[str]) -> str` (added during VERIFY);
    `pytest_argv(areas: frozenset[str]) -> tuple[str, ...]`; the `--changed` option of
    `scripts/run_gates.py`; the `green` and `verify` steps of `scripts/flow.py` and the constant of
    `scripts/flow_qa.py`, `CHANGED_GATES: tuple[str, ...]`.
  - Red: the new tests fail (no module, no option, no step) before the code.
  - Code: `scripts/gate_sets.py` (new), `scripts/run_gates.py`, `scripts/flow.py`,
    `scripts/flow_qa.py`.
  - Run: `uv run pytest tests/tooling/unit/test_gate_sets.py tests/tooling/unit/test_run_gates.py
    tests/tooling/unit/test_flow.py tests/shared/unit/test_coverage_gate.py -q --tb=line -rf`,
    then `uv run python scripts/run_gates.py --changed`.

## 3. The guard and the instructions (design D5; Lead)

- [x] 3.1 Test engineer run C (the same run as 2.1) also edits the guard test; the Lead makes it
  green in `scripts/guard_makers.py` (a guard script).
  - Tests: `tests/tooling/unit/test_guard_makers.py`: the guard admits `uv run python
    scripts/run_gates.py --changed` for every maker lane, and denies any other option (`--logs x`,
    `--changed extra`); the deny text names both commands.
  - Reuse: the allow and deny cases already in `test_guard_makers.py`.
  - Design: D5.
  - Signatures: none new.
  - Red: the guard denies `--changed` before the edit.
  - Code: `scripts/guard_makers.py` (Lead).
  - Run: `uv run pytest tests/tooling/unit/test_guard_makers.py -q --tb=line -rf`.
- [x] 3.2 The Lead edits the instruction files: `.claude/agents/software-engineer.md`,
  `.claude/agents/devops-engineer.md` (their Bash tables and gate lines),
  `.claude/skills/change-lifecycle/SKILL.md` (BUILD step 3, VERIFY), `docs/team/profile.md`
  (Scripts), `.claude/commands/deliver.md`, `STRUCTURE.md`, `README.md` if it lists the scripts.
  Added in BUILD: `gate_sets.py` as a check script (the profile's check scripts and watched
  paths; `CHECK_INPUTS` in `scripts/lane_ops.py` by the devops engineer, its tests' counts by
  test engineer runs F and G); the docs that named a moved test (`STRUCTURE.md`,
  `qa/README.md`, `qa/DEFECTS.md`, `.claude/rules/adr.md`, the profile's opening);
  `.claude/rules/testing.md` and `CLAUDE.md` cite ADR-36.
  - Tests: `tests/tooling/unit/test_maker_commands.py` (the agent tables against the guard) and
    `tests/shared/unit/test_maker_commands_shared.py` if run A makes it, `tests/records/unit`.
  - Reuse: none.
  - Design: D5.
  - Signatures: none.
  - Run: `uv run pytest tests/tooling/unit/test_maker_commands.py tests/records -q --tb=line -rf`,
    then `uv run python scripts/run_gates.py`.
- [x] 3.3 The Lead checks the collected count equals the count before group 1, runs the full gate,
  and at CLOSE marks ADR-36 accepted and ADR-26 superseded and updates RK-35.
