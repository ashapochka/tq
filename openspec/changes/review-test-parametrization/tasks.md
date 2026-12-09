# Tasks

Backlog items: every group serves B-165.

## 1. Measurements (Lead)

- [x] 1.1 The measurer run of design D2 (a scratchpad folder the Lead names, time box
  20 min): P1 size, P2 clusters, P3 Gherkin, P4 case overlap. Keep the tables for the
  report.
- [x] 1.2 Rank the areas by P2 lines saved and choose up to three for the code review (D3),
  the pilot file's area always among them; record the choice and its reason.

## 2. Reviews (Lead starts the runs, in parallel)

- [x] 2.1 The code-reviewer runs of D3, one per chosen area, each time-boxed at 10 min.
- [x] 2.2 The architect audit of D4, time-boxed at 10 min.
- [x] 2.3 The stack-evaluator run of D5, time-boxed at 20 min (2.3 may start with 1.1, as it
  needs no measurements).

## 3. Pilot (test engineer)

- [x] 3.1 Rewrite `tests/records/unit/test_spec_review_records.py` as D6 says.
  Tests: tests/records/unit/test_spec_review_records.py
  Reuse: none from `tests/support/` today (the file imports only `re`, `datetime.date`,
  `pathlib.Path` and `pytest`); a helper the code reviewer proposes stays inside the file
  Design: D1, D6
  Signatures: none new
  Run: uv run pytest tests/records/unit/test_spec_review_records.py -q --tb=line -rf
- [x] 3.2 (Lead) The D6 checks: the test fingerprint check, the file's before and after
  figures, the mutation runner's run of each case cut, and the full gate.

## 4. Report and checks (Lead)

- [x] 4.1 Triage every finding, then write `docs/reviews/test-suite/2026-12-09.md` and its
  appendix `2026-12-09-cuts.md` as D7 says.
- [x] 4.2 `scripts/architecture_candidates.py` (no TRIGGER expected), the `verify` task and
  its code review, triaged.
- [x] 4.3 `/qa review-test-parametrization` (a confirmation run), with exact results.
- [x] 4.4 The gate command with exact counts, then the acceptance report (G2) with the
  proposals under "Decisions for you" (D8).
