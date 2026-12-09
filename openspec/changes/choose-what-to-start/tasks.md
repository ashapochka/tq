# Tasks

Backlog items: B-173. The Lead edits the skills, the roster, `CLAUDE.md` and the lessons
record (group 1) and runs the integration checks (group 2). No tests and no code: no maker
group.

## 1. The edits and the evals (Lead)

- [x] 1.1 The evals baseline: three prompts on sonnet with the old `propose.md` and SKILL.md
  text (D8, B-173).
- [x] 1.2 `change-lifecycle` `propose.md`: the section Choosing what to start, step 1's first
  sentence, the answer and the chosen run (D1, D2, D3, B-173).
- [x] 1.3 `change-lifecycle` SKILL.md: the Phase files row and the Notices bullet (D6, B-173).
- [x] 1.4 `docs/team/roster.md`: the standing entry under Standing authorizations (D4,
  B-173).
- [x] 1.5 `CLAUDE.md`: the Workflow bullet and the notices bullet (D5, B-173).
- [x] 1.6 `docs/team/lessons.md`: the entry L-73, user-correction (D7, B-173).
- [x] 1.7 The evals with the new text, recorded in `evals.md` (D8, B-173).
  - Run: `uv run python scripts/run_gates.py`.

## 2. Integration checks

- [x] 2.1 The `verify` task (B-173).
- [x] 2.2 A `prompt-auditor` pass (the change edits skill files); no code, so no
  `code-reviewer` run and no mutations (B-173).
- [x] 2.3 `/qa choose-what-to-start` (the product is unchanged: the pack only) and an exact
  report of its results (B-173).
- [x] 2.4 `/architect review choose-what-to-start`, only if the `verify` task prints TRIGGER
  (B-173).
