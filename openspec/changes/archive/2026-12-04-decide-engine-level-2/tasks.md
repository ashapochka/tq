# Tasks

Backlog items: every group serves B-73. The Lead makes every group; no maker runs, since no
code, test or spec changes.

## 1. Spike (Lead, with the scratchpad spike agent)

- [x] 1.1 The spike agent (`[decide-engine-level-2] spike`, sonnet / medium, writes only to the
  scratchpad, `Backlog items this run serves: B-73`) runs S1 to S3 of design D1 in the
  scratchpad worktree, time-boxed at 20 min, and reports the measures table.
- [x] 1.2 The Lead runs W1 (the workflow with one `test-engineer` agent in worktree
  isolation).
- [x] 1.3 The Lead writes `spike.md` from both, compares the main checkout's
  `git status --porcelain` with its state before the spike, and removes the worktrees and
  their branches.

## 2. Decision (Lead)

- [x] 2.1 Run `/architect decide` with D2's question and inputs (run description
  `[decide-engine-level-2] architect`, `Backlog items this run serves: B-73`), time-boxed at
  20 min. Show its report and its recommendation with its confidence.
- [x] 2.2 Triage the report by the findings policy, then write ADR-35 as `proposed` with its
  index row, and, if it adopts level 2, the new backlog item with its estimate and the risk
  register entry. Makes `uv run pytest tests/unit/test_arch_docs.py
  tests/unit/test_backlog.py tests/unit/test_plan.py` pass with them. Run: `uv run python
  scripts/run_gates.py`.
  Built (corrected during apply): ADR-35 keeps level 2 deferred, so no risk register entry is
  added (RK-35 is the adoption change's); B-129 added and parked, the
  comeback of level 2; B-130 added, unplaced, the architect's F-01; a one-line pointer to ADR-35 added at the end of ADR-23's
  Consequences.

## 3. Integration checks (Lead)

- [x] 3.1 The `verify` task (it runs `scripts/architecture_candidates.py`), and `/architect
  review decide-engine-level-2` if it prints a TRIGGER; its report.
- [x] 3.2 The `code-reviewer` pass on the change's diff, built as the lifecycle says, and the
  triaged findings.
- [x] 3.3 `/qa decide-engine-level-2` (a confirmation run) and an exact report of its
  results.
- [x] 3.4 The gate command, with exact counts, then the acceptance report (G2), with the
  spike's `total_cost_usd` figures added by hand to the change's cost.
