# Tasks

Backlog items: every group serves B-145. Two test-engineer runs write the red tests and
make the test-support moves (run A: the moves in task 1.4, a mechanical migration, first;
run B: the new tests of tasks 1.1 to 1.3, 2.1 and 2.2 and the records test of 3.4; the files
exceed about 8, so two runs, L-44). The devops engineer builds groups 1 and 2 in order; the
Lead does group 3; group 4 closes.

## 1. The marker, `key_table` and the test-support moves (devops engineer; moves: test engineer)

- [x] 1.1 The boundary marker: `COPY_BOUNDARY`, `append_boundary` and the reset in
  `read_estimates` (FT-J).
  - Tests: `tests/team/unit/test_records.py`.
  - Reuse: the `read_estimates` tests and sample tables in that file.
  - Design: D2.
  - Signatures: `COPY_BOUNDARY = "copy boundary"`;
    `append_boundary(text: str, day: date) -> str` (raises `ValueError` without a table);
    `read_estimates` unchanged in signature.
  - Run: `uv run pytest tests/team/unit/test_records.py -q --tb=line -rf`.
  - Code: `scripts/team/team_lib/estimates.py`.
- [x] 1.2 `key_table` moves into the core with its samples (D3).
  - Tests: `tests/team/unit/test_repo_map.py`.
  - Reuse: the existing tests of `repo_map` in that file; the samples of
    `tests/support/map_key_checks.py` that exercise `key_table`.
  - Design: D3.
  - Signatures: `key_table(text: str) -> dict[str, str]` in
    `scripts/team/team_lib/repo_map.py`.
  - Run: `uv run pytest tests/team/unit/test_repo_map.py tests/records -q --tb=line -rf`.
  - Code: `scripts/team/team_lib/repo_map.py`.
- [x] 1.3 H1: the KPI windows, the analysis functions and the charts take an empty list; fix
  only what the test shows failing.
  - Tests: `tests/team/unit/test_kpis.py`, `tests/team/unit/test_analysis.py`,
    `tests/team/unit/test_team_charts.py` (as fits).
  - Reuse: the helpers and sample rows of those files.
  - Design: Test strategy; ADR-41, Context (H1).
  - Signatures: none new.
  - Run: `uv run pytest tests/team/unit/test_kpis.py tests/team/unit/test_analysis.py tests/team/unit/test_team_charts.py -q --tb=line -rf`.
  - Code: `scripts/team/team_lib/kpis.py`, `scripts/team/team_lib/analysis.py`,
    `scripts/team/team_charts.py`, only if H1 needs a fix.
- [x] 1.4 Test engineer (run A, first): move `tests/support/git_repo.py` to
  `tests/team/team_support/git_repo.py` and update its importers. (Run B, not this run,
  changes `tests/support/map_key_checks.py` to import `key_table` from `repo_map`: red by
  its import error until 1.2's code.)
  - Tests: `tests/shared/unit/test_git_helper.py`, `tests/shared/unit/test_test_areas.py`,
    `tests/tooling/unit/test_lane_fingerprint.py`, `tests/tooling/unit/test_review_diff.py`,
    `tests/tooling/unit/test_gate_sets.py`, `tests/tooling/unit/test_run_gates.py`,
    `tests/tooling/unit/test_architecture_candidates.py`,
    `tests/tooling/unit/qa/test_qa_run_cli.py`, `tests/records/unit/test_structure_map.py`;
    the helper `tests/team/team_support/git_repo.py`; `tests/shared/unit/test_structure_map_shared.py`.
  - Reuse: none new.
  - Design: D3, D4.
  - Signatures: none new (`git()` unchanged).
  - Run: `uv run pytest tests/shared tests/tooling tests/records -q --tb=line -rf`.
  - Note: the helper path in `test_git_helper.py` and in `test_gate_sets.py` line 74 change;
    `.claude/rules/testing.md`'s sentence is the Lead's edit (task 3.5).
    The tests of `test_structure_map.py` that use `git()` move into
    `tests/shared/unit/test_structure_map_shared.py` (design D4).

## 2. The copy command (devops engineer)

- [x] 2.1 The library: which files, the refusals, the copying, the skeletons and the empty
  run records (FT-I, FT-H).
  - Tests: `tests/team/unit/test_copy_core.py`, `tests/shared/unit/test_copy_core_shared.py`.
  - Reuse: `team_support.git_repo.git()` (after 1.4); `repo_map.read_keys`,
    `repo_map.key_table`, `kinds.SCRIPT_LABELS`; `estimates.append_boundary`; a sample
    repository built in `tmp_path`.
  - Design: D1; ADR-41 rules 2 to 5.
  - Signatures: `copy_core(source: Path, target: Path, force: bool, today: date) -> CopyResult`
    and `class CopyRefused(Exception)` in `scripts/team/team_lib/core_copy.py`;
    `profile_skeleton(source_profile: str) -> str`,
    `map_skeleton(source_text: str, written: list[str]) -> str`,
    `empty_record(name: str, text: str) -> str` in
    `scripts/team/team_lib/skeletons.py`; `CopyResult` is a dataclass with `copied: int`,
    `written: int`, `replaced: list[str]`, `warnings: list[str]`.
  - Run: `uv run pytest tests/team/unit/test_copy_core.py tests/shared/unit/test_copy_core_shared.py -q --tb=line -rf`.
  - Code: `scripts/team/team_lib/core_copy.py`, `scripts/team/team_lib/skeletons.py`.
- [x] 2.2 The command: `main(argv)` with the usage line, the exact refusal, warning and
  success texts, and one subprocess test that it runs as a command.
  - Tests: `tests/team/unit/test_copy_core.py`.
  - Reuse: the sample repository of 2.1.
  - Design: D1.
  - Signatures: `main(argv: list[str] | None = None) -> int` in `scripts/team/copy_core.py`.
  - Run: `uv run pytest tests/team/unit/test_copy_core.py -q --tb=line -rf`.
  - Code: `scripts/team/copy_core.py`.

## 3. The skill, its evals and the wiring (Lead)

- [x] 3.1 Lead: the evals plan and the baseline runs, before the skill is written (D7).
- [x] 3.2 Lead: `.claude/skills/team-adoption/SKILL.md` (D5).
- [x] 3.3 Lead: the with-skill runs, the grading, the dry run in the scratchpad, the triaged
  findings, and `evals.md` in the change folder (D7).
- [x] 3.4 Lead: the loader and the records test: `change-lifecycle` names `team-adoption`;
  the test engineer's records test in `tests/records/unit/test_team_docs.py` passes.
  - Tests: `tests/records/unit/test_team_docs.py`.
  - Reuse: the helpers of that file.
  - Design: D6, Test strategy.
  - Signatures: none new.
  - Run: `uv run pytest tests/records/unit/test_team_docs.py -q --tb=line -rf`.
- [x] 3.5 Lead: the wiring of D2's two sentences (`docs/team/estimates.md` head,
  `effort-estimation`), D4's rule sentence (`.claude/rules/testing.md`), and D6: `STRUCTURE.md`,
  the profile Scripts line, the five ADR amendment lines and QS-15's measure, and the roster
  row if it lists the Lead's skills. Run: `uv run python scripts/run_gates.py`.

## 4. Integration checks

- [x] 4.1 The `verify` task.
- [x] 4.2 A `code-reviewer` pass on the change's diff, and a `prompt-auditor` pass (the
  change edits skill files), with the triaged findings.
- [x] 4.3 `/qa add-team-adoption-skill` and an exact report of its results (the product is
  unchanged: the pack).
- [x] 4.4 `/architect review add-team-adoption-skill` only if the verify task prints TRIGGER.
