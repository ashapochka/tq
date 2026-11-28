# Tasks

Backlog items: every group serves B-67. The Lead does every task; no maker runs, since no
code, test or spec changes.

## 1. Measurements (Lead)

- [x] 1.1 Write the scratchpad measurement scripts of design D2 and run them: M1 size, M2
  time, M3 overlap (coverage data in the scratchpad), M4 parametrization, M5 gate use. Keep
  the tables for the report.
- [x] 1.2 Rank the areas by M2 time and M3 subset candidates and choose up to three for the
  code review (D3); record the choice and its reason.

## 2. Reviews (Lead starts the runs)

- [x] 2.1 The code-reviewer runs of D3, one per chosen area, with their all-added diffs,
  figures and brief, in parallel, each time-boxed at 10 min.
- [x] 2.2 The architect audit of D4, time-boxed at 10 min, in parallel with 2.1.
- [x] 2.3 The test engineer's records table and the six transcript digests of D5 steps 1
  and 2, then the transcript reviewer of step 3, time-boxed at 20 min.

## 3. Report and integration checks (Lead)

- [x] 3.1 Triage every finding, write `docs/reviews/test-suite/2026-11-28.md` as D6 says,
  and add its line to `STRUCTURE.md`. Makes `uv run pytest tests/unit/test_structure_map.py`
  pass with it.
- [x] 3.2 `scripts/architecture_candidates.py` (no TRIGGER expected), the `code-reviewer`
  pass on the change's diff (the `verify` task), and the triaged findings.
- [x] 3.3 `/qa review-test-suite` (a confirmation run) and an exact report of its results.
- [x] 3.4 The gate command, with exact counts, then the acceptance report (G2) with the
  proposals under "Decisions for you" (D7).

## 4. The two major gaps (test engineer; added at G2, design D8)

- [x] 4.1 `tests/unit/qa/test_sandbox.py::test_build_env_refuses_a_variable_that_isolates_the_sandbox`
  gains the cases `XDG_CONFIG_HOME` and `XDG_CACHE_HOME` (A-F09). Red by the mutation
  `scripts/qa_lib/sandbox.py:17 | drop "XDG_CONFIG_HOME"` (and then `"XDG_CACHE_HOME"`).
- [x] 4.2 `tests/unit/domain/due/test_parse_due.py::test_accepted_forms_from_a_tuesday_morning`
  gains the case `today` (09:00 that day) (C-F05). Red by the mutation
  `src/tq/domain/due/resolve.py:109 | drop " and moment <= local_now"`.
