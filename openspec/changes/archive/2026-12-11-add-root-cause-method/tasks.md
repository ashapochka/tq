# Tasks

Backlog item: B-167 (merged B-168). The Lead edits the skills (group 1) and runs the integration
checks (group 2). No tests and no code: no maker group.

## 1. The skill edits (Lead)

- [x] 1.1 Baseline eval runs: the three prompts on sonnet against a copy of the old
  `tdd-red-green` (D3).
- [x] 1.2 Write the section "When the cause is not plain" in `tdd-red-green`, between "Rules"
  and "Who does which step" (D1).
- [x] 1.3 Eval runs on the new version; grade, revise, and record `evals.md` in the change
  folder (D3).
- [x] 1.4 `exploratory-testing`, "Reproduce minimally": shrink by halves, and report a
  sometimes-failing repro with how often it failed in how many runs (D2).
  - Run: `uv run python scripts/run_gates.py`.

## 2. Integration checks

- [x] 2.1 The `verify` task.
- [x] 2.2 A `prompt-auditor` pass (the change edits skill files) and a `code-reviewer` pass on
  the diff, with the triaged findings.
- [x] 2.3 The QA pack only (`qa-start` and `qa-end`; no QA engineer run, the product is
  unchanged) and an exact report of its results.
- [x] 2.4 `/architect review add-root-cause-method`, only if the `verify` task prints TRIGGER.
