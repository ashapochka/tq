# Tasks

Backlog items: every group serves B-109. The Lead does every task; no maker runs, since no
code, test or spec changes.

## 1. Evaluation and decision draft (Lead)

- [x] 1.1 Run `/stack` with the question and drivers of design D1 (run description
  `[choose-notification-channel] stack`, `Backlog items this run serves: B-109`),
  time-boxed at 20 min. Show its report and its recommendation with its confidence.
- [x] 1.2 Triage the report by the findings policy, then write ADR-27 as `proposed` with
  its index row, B-112's estimate note (D2) and RK-21's mitigation as the ADR settles it.
  Makes `uv run pytest tests/unit/test_arch_docs.py tests/unit/test_backlog.py
  tests/unit/test_plan.py` pass with them. Run: `uv run python scripts/run_gates.py`.

## 2. Integration checks (Lead)

- [x] 2.1 `scripts/architecture_candidates.py` (through the `verify` task), and
  `/architect review choose-notification-channel` if it prints a TRIGGER; its report.
- [x] 2.2 The `code-reviewer` pass on the change's diff, built as the lifecycle says, and
  the triaged findings.
- [x] 2.3 `/qa choose-notification-channel` (a confirmation run) and an exact report of its
  results.
- [x] 2.4 The gate command, with exact counts, then the acceptance report (G2).
