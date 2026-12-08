# Tasks

Backlog items: groups 1 to 3 serve B-146; group 4 serves B-149 and B-146; group 5 closes
both. Two test-engineer runs write the tests (run A: group 1; run B: group 3); the Lead
builds groups 2 to 5 (the skill files and the guard script are the Lead's lane).

## 1. Tests (test engineer; the Lead makes them green in group 2)

- [x] 1.1 The helper `lifecycle_text()`, the migration of the tests that read the skill, and
  the new tests (a) to (e).
  - Tests: `tests/records/unit/test_team_docs.py`, `tests/records/unit/test_team_profile.py`.
  - Reuse: `support.team_files` (`ROOT`, both test files already import it); the
    skill-reading tests and `entry_points()` in those files.
  - Design: D4.
  - Signatures: `lifecycle_text() -> str` in `tests/support/team_files.py`: `SKILL.md`
    followed by each phase file in the order the core's Phase files table lists them.
  - Run: `uv run pytest tests/records/unit/test_team_docs.py tests/records/unit/test_team_profile.py -q --tb=line -rf`.
  - Note: red are (a), (b), (c) and (e); (d) and the migrated tests pass on the current
    file by design (boundary guards, `--passing`).

## 2. The split (Lead)

- [x] 2.1 Move each phase's text unchanged into its file, write the core's new parts (the
  Phase files table, the reading rule, the revised description), the first line and the
  table of contents of each reference file, and fix the "below"/"above" references (D1 to
  D3).
  - Tests: group 1's tests.
  - Design: D1, D2, D3.
  - Run: `uv run pytest tests/records/unit/test_team_docs.py tests/records/unit/test_team_profile.py -q --tb=line -rf`.
- [x] 2.2 Diff the concatenated old and new text: nothing lost or duplicated beyond D2's
  list.
- [x] 2.3 `STRUCTURE.md`'s `.claude/skills/` entry (D5). Run: `uv run python scripts/run_gates.py`.

## 3. The phase guard (test engineer, run B; the Lead makes it green: a guard script)

- [x] 3.1 Tests of every mode, step, gate and denial text of D9, through `main` with a hook
  payload on standard input and `XDG_STATE_HOME` in `tmp_path`, and one subprocess run of
  the script; ADR-42's fitness tests (a) to (d); the three modules in `PROTECTED_SCRIPTS`.
  - Tests: `tests/tooling/unit/test_guard_phase.py` (new); the protected-scripts test in
    `tests/tooling/unit/test_guard_makers.py` if it lists them.
  - Reuse: the payload and `main` helpers of `tests/tooling/unit/test_claude_guard.py` and
    `tests/tooling/unit/test_guard_draft.py`, as patterns.
  - Design: D9.
  - Signatures: `main(argv: list[str]) -> int` in `scripts/guard_phase.py` (`argv[1]` the
    mode: `prompt`, `record`, `reset` or `check`; hook JSON on standard input; prints a JSON
    answer only for a denial or added context; always returns 0).
  - Run: `uv run pytest tests/tooling/unit/test_guard_phase.py tests/tooling/unit/test_guard_makers.py -q --tb=line -rf`.
- [x] 3.2 The Lead writes `scripts/guard_phase.py`, `scripts/guard_phase_record.py`,
  `scripts/guard_phase_steps.py` and their `PROTECTED_SCRIPTS` lines, adds
  the four hooks to `.claude/settings.json`, the phase guard to the core's Phase files
  section, the profile's Scripts and `STRUCTURE.md`, and L-69's adapter lines (D9, Docs).
  Run: `uv run python scripts/run_gates.py --changed`.

## 4. Trial evals and skill-authoring's exemption (Lead)

- [x] 4.1 The new-skill runs of P1, P2 and P3, the grading and pruning of the assertions,
  and `evals.md` in the change folder, with the baseline (D6).
- [x] 4.2 The decision on the exemption by the result, and the edit of
  `.claude/skills/skill-authoring/SKILL.md` if it is dropped (D7).

## 5. Integration checks

- [x] 5.1 The `verify` task.
- [x] 5.2 A `code-reviewer` pass on the change's diff, and a `prompt-auditor` pass (the
  change edits a skill, the map, the profile and the hook settings), with the triaged
  findings; the architecture review if the `verify` task prints a TRIGGER.
- [x] 5.3 `/qa split-change-lifecycle` (the pack only: the product is unchanged) and an
  exact report of its results.
- [x] 5.4 The acceptance report, with ADR-42 (proposed), RK-25's proposed line and RK-47 (D8).
