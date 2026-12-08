# Tasks

Backlog item: B-161. The Lead edits the skills (group 1) and runs the integration checks
(group 2). No tests and no code: no maker group.

## 1. The skill edits (Lead)

- [x] 1.1 `verify.md`: the Mutations bullet, the triage paragraph and the second-round
  "prove each test fix" sentence (D1, D2, D3).
- [x] 1.2 `mutation-spot-check`: the "Running one" heading and the worktree line (D1, D3).
- [x] 1.3 `agents.md`: name the mutation run's model beside the stand-in rule, only if it
  must (D3).
  - Run: `uv run python scripts/run_gates.py`.

## 2. Integration checks

- [x] 2.1 The `verify` task.
- [x] 2.2 A `prompt-auditor` pass (the change edits skill files) and a `code-reviewer` pass
  on the diff, with the triaged findings. A first real use: the code reviewer's mutations
  (if any) run through the new mutation run, as a trial (D1).
- [x] 2.3 `/qa offload-verify-checks` (the product is unchanged: the pack only) and an exact
  report of its results.
- [x] 2.4 `/architect review offload-verify-checks`, only if the `verify` task prints TRIGGER.
