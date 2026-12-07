# Tasks

Backlog items: every group serves B-143. The Lead makes every group; no maker runs, since no
code, test or spec changes. Each group needs no Tests, Reuse, Signatures or Code lines.

## 1. Research (Lead, with two stack-evaluator runs)

Tests: none. Reuse: none. Design: D1, D5. Signatures: none. Code: none. Run: none.

- [x] 1.1 The `stack-evaluator` run for area A (design D1), time-boxed at 20 min, run
  description `[research-team-skills] stack`, `Backlog items this run serves: B-143`.
- [x] 1.2 The `stack-evaluator` run for area B (design D1), started together with 1.1, same
  time box and run description.
- [x] 1.3 The Lead saves both tables into `research.md`, in sections "Area A candidates" and
  "Area B candidates".

## 2. Comparison (Lead, with the drafter)

Tests: none. Reuse: none. Design: D2. Signatures: none. Code: none. Run: none.

- [x] 2.1 The `drafter` run (sonnet / medium) adds the section "Comparison" to `research.md`
  per D2, run description `[research-team-skills] drafter`, `Backlog items this run serves:
  B-143`.

## 3. Proposal (Lead)

Tests: none. Reuse: none. Design: D3, D4. Signatures: none. Code: none. Run: none.

- [x] 3.1 The Lead writes the section "Proposal" of `research.md` per D3, with each estimate
  made with `effort-estimation`, and checks the sources of the top-ranked entries.
- [x] 3.2 The Lead publishes the report as a private claude.ai artifact per D4 and puts its
  link in the report's header.

## 4. Integration checks (Lead)

Tests: none. Reuse: none. Design: D6, D7. Signatures: none. Code: none.

- [x] 4.1 The `verify` task (it runs the full gate and `scripts/architecture_candidates.py`),
  and `/architect review research-team-skills` if it prints a TRIGGER. Run: `uv run python
  scripts/flow.py verify <base> <scratch folder>`.
- [x] 4.2 The `code-reviewer` pass on the change's diff, and the triaged findings. Run: none.
- [x] 4.3 `/qa research-team-skills` (a confirmation run) and an exact report of its
  results. Run: per the `/qa` command.
- [x] 4.4 The acceptance report (G2), in which the user picks proposals; each pick becomes a
  backlog item with a trigger and an estimate at CLOSE. Run: none.
