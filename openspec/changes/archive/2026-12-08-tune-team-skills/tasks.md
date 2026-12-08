# Tasks

Backlog items: B-150, B-151, B-152. The Lead edits the skills (group 1) and runs the
integration checks (group 2). No tests and no code: no maker group.

## 1. The skill edits (Lead)

- [x] 1.1 `tdd-red-green`: the Rules bullet after the hermetic-test bullet (D1, B-150).
- [x] 1.2 `team-retro`: step 5, the `/skill-doctor` sentence after the line-count sentence
  (D2, B-151).
- [x] 1.3 `exploratory-testing`: the SFDPOT bullet, last in "Heuristics for corner cases"
  (D3, B-152).
  - Run: `uv run python scripts/run_gates.py`.

## 2. Integration checks

- [x] 2.1 The `verify` task.
- [x] 2.2 A `prompt-auditor` pass (the change edits skill files); no code, so no
  `code-reviewer` run and no mutations.
- [x] 2.3 `/qa tune-team-skills` (the product is unchanged: the pack only) and an exact
  report of its results.
- [x] 2.4 `/architect review tune-team-skills`, only if the `verify` task prints TRIGGER.
