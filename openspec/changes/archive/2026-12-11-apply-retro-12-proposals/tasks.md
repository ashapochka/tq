# Tasks

Backlog items: B-200, B-201, B-202, B-203, B-204, B-205, B-212. The Lead makes the edits
(group 1), each from its Old/New pair in the design, and runs the integration checks
(group 2). No tests and no code: no maker group.

## 1. The edits (Lead)

- [x] 1.1 `test-engineer`: step 2, the Tests report line, Doubts and a `Not run` line (D1,
  B-200).
- [x] 1.2 `devops-engineer`: table rows, the rerun and search rule, step 1 and step 4; and
  `docs/team/profile.md`, Build and environment: the module size limit (D2, B-201).
- [x] 1.3 `qa-engineer`: step 4, read a failing scenario back and a pinned message against
  its input (D3, B-202).
- [x] 1.4 `code-reviewer` (What you read first) and `review-checklist` (Tests) (D4, B-203).
- [x] 1.5 `spec-reviewer`: the delta reading as a sequence (D5, B-204).
- [x] 1.6 `cli-ux-heuristics`: message-clarity bullet (D6, B-204).
- [x] 1.7 `prompt-audit`: the guard read and the `unfollowable-step` category (D7, B-204).
- [x] 1.8 `drafter`: search tools and record reads (D8, B-204).
- [x] 1.9 `change-lifecycle` `SKILL.md`: the file-tool rule (D9, B-205).
- [x] 1.10 `change-lifecycle` `accept.md`: the small report and the class of a process
  finding (D10, B-205).
- [x] 1.11 `change-lifecycle` `agents.md`: the timer (D11, B-205).
- [x] 1.12 `team-retro` step 1: test-weakness findings counted against the maker (D12,
  B-205).
- [x] 1.13 `change-lifecycle` `propose.md` step 7: no G1 notice in a picked run (D13,
  B-212).
  - Run: `uv run python scripts/run_gates.py`.

## 2. Integration checks

- [x] 2.1 The `verify` task.
- [x] 2.2 A `prompt-auditor` pass over every edited file (the change edits agent and skill
  files); no code, so no `code-reviewer` run and no mutations.
- [x] 2.3 `/qa apply-retro-12-proposals` (the product is unchanged: the pack only) and an
  exact report of its results.
- [x] 2.4 `/architect review apply-retro-12-proposals`, only if the `verify` task prints
  TRIGGER.
