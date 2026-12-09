# Tasks

Backlog items: B-164. The Lead edits the skills and the lessons record (group 1) and runs
the integration checks (group 2). No tests and no code: no maker group.

## 1. The skill edits (Lead)

- [x] 1.1 `change-lifecycle` SKILL.md: the last bullet of "Starting a change", Asking the
  user (D1, B-164).
- [x] 1.2 `change-lifecycle` `propose.md`: step 2's sentence on short rounds (D2) and the G1
  brief's Open questions line (D3, B-164).
- [x] 1.3 `change-lifecycle` `accept.md`: the "Decisions for you" placeholder (D4, B-164).
- [x] 1.4 `change-lifecycle` `groom.md`: step 5, the plan brief's Questions line (D5, B-164).
- [x] 1.5 `team-adoption` SKILL.md: the bullet "Ask the user, in one short round" (D6,
  B-164).
- [x] 1.6 `docs/team/lessons.md`: the entry L-71, user-correction (D7, B-164).
  - Run: `uv run python scripts/run_gates.py`.

## 2. Integration checks

- [x] 2.1 The `verify` task.
- [x] 2.2 A `prompt-auditor` pass (the change edits skill files); no code, so no
  `code-reviewer` run and no mutations.
- [x] 2.3 `/qa improve-user-interviews` (the product is unchanged: the pack only) and an
  exact report of its results.
- [x] 2.4 `/architect review improve-user-interviews`, only if the `verify` task prints
  TRIGGER.
