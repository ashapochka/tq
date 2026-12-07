# Tasks

Backlog items: every group serves B-144. One test-engineer run (group 1); the Lead writes the
skill and the wiring and makes it green (group 2, all in the Lead's lane) and does group 3.

## 1. The wiring and licence tests (test engineer)

- [x] 1.1 The four tests (a) to (d) of design.md Test strategy.
  - Tests: `tests/records/unit/test_team_docs.py`.
  - Reuse: `listed_skills`, `roster_skill_rows`, `agent_files` and `frontmatter` in that
    file; `SKILL_PATH` and `skills_read_by_path`, moved to `tests/support/team_files.py`
    at the code review (corrected during apply; first named in
    `tests/records/unit/test_team_profile.py`).
  - Design: D2, D3, Test strategy.
  - Signatures: none new.
  - Run: `uv run pytest tests/records/unit/test_team_docs.py -q --tb=line -rf`.
  - Red: each fails because the skill folder and the wiring do not exist yet.

## 2. The skill, its evals and the wiring (Lead)

- [x] 2.1 Lead: the evals plan and the baseline runs (D4).
- [x] 2.2 Lead: `.claude/skills/skill-authoring/SKILL.md`, `LICENSE.txt` and `NOTICE.md`
  (D1, D2).
- [x] 2.3 Lead: the with-skill runs, the grading and `evals.md` in the change folder (D4).
- [x] 2.4 Lead: the wiring (D3): prompt-auditor, drafter, roster, change-lifecycle,
  `STRUCTURE.md`. Makes 1.1 pass. Run: `uv run python scripts/run_gates.py`.

## 3. Integration checks

- [x] 3.1 The `verify` task.
- [x] 3.2 A `code-reviewer` pass on the change's diff, and a `prompt-auditor` pass (the
  change edits agent and skill files), with the triaged findings.
- [x] 3.3 `/qa add-skill-authoring-skill` and an exact report of its results (the product is
  unchanged: the pack).
- [x] 3.4 `/architect review add-skill-authoring-skill` only if the verify task prints
  TRIGGER (it printed none: no architecture review ran).
