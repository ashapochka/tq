# Tasks

Backlog item: B-178. The Lead edits the process skill (group 1) and runs the integration checks
(group 2). No tests and no code: no maker group.

## 1. The light-lane rule (Lead)

- [x] 1.1 Edit the light-lane paragraph of `.claude/skills/change-lifecycle/SKILL.md`: the
  reviewer's mutations run in one mutation run as `verify.md` says, and the test fixes are
  proved in one more such run after them, in place of BUILD step 2's own mutation, with no
  reviewer rerun (D1); the fixes go to the maker of their lane in one run per lane, with BUILD
  steps 1 and 4, step 2 for the test engineer and step 3 for a code maker, and the Lead's own
  fixes go through one `drafter` run when there are more than two (D2); stated once, pointing
  to `verify.md` (D3) (corrected during apply: the plan spoke of rounds and one mutation run).
  - Run: `uv run python scripts/run_gates.py`.

## 2. Integration checks

- [x] 2.1 The `verify` task.
- [x] 2.2 A `prompt-auditor` pass (the change edits a skill file) and a `code-reviewer` pass on
  the diff, with the triaged findings.
- [x] 2.3 The QA pass: `qa-start`, a QA engineer run that writes the log entry with no gaps,
  `qa-end`, and an exact report of its results.
- [x] 2.4 `/architect review offload-light-lane-verify`, only if the `verify` task prints
  TRIGGER.
