# Tasks

Backlog items: every group serves B-153. The Lead makes every group; no maker runs, since no
code, test or spec changes. Each group needs no Tests, Reuse, Signatures or Code lines.

## 1. Research (Lead, with one stack-evaluator run and one drafter run)

Tests: none. Reuse: none. Design: D1, D2, D3, D4. Signatures: none. Code: none. Run: none.

- [x] 1.1 The `stack-evaluator` run for area C (design D1), background, time-boxed by the
  `other` row of the KPI record, run description `[research-debugging-skill] stack`,
  `Backlog items this run serves: B-153`.
- [x] 1.2 The Lead saves the table into `research.md`, section "Area C candidates".
- [x] 1.3 The `drafter` run (sonnet / medium) adds the section "Comparison" to `research.md`
  per D2, run description `[research-debugging-skill] drafter`, `Backlog items this run
  serves: B-153`.
- [x] 1.4 The Lead writes the section "Proposal" of `research.md` per D3, with each estimate
  made with `effort-estimation` and its Correction line.
- [x] 1.5 Each add or modify entry becomes a backlog item (kind tooling, origin
  research-debugging-skill, trigger "a grooming places it") and is listed under "Not yet
  placed" in `PLAN.md`.

## 2. Integration checks (Lead)

Tests: none. Reuse: none. Design: D5, D6. Signatures: none. Code: none.

- [x] 2.1 The `verify` task (it runs the full gate and `scripts/architecture_candidates.py`),
  recording the tests run. Run: `uv run python scripts/flow.py verify <base> <scratch
  folder>`.
- [x] 2.2 One `code-reviewer` run on the change's diff, and the triaged findings. Run: none.
- [x] 2.3 `/qa research-debugging-skill`, pack only, and an exact report of its results.
  Run: per the `/qa` command.
- [x] 2.4 `/architect review research-debugging-skill`, only if 2.1 prints a TRIGGER. Run:
  none.
