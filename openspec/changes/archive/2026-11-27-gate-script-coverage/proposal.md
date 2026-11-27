# Proposal

## Why

The test gate measures branch coverage of `src/tq` only, so the helper scripts under
`scripts/` (QA runner, cost ledger, candidate scripts, traceability check, the QA guard
hook and their libraries) can lose tests without any gate failing. The code review of
add-team-lifecycle found two untested paths in new script code that way (B-26). Its trigger
has fired: Stage 2 (B-27) is archived.

## What Changes

- The coverage gate measures `scripts/` as well as `tq`.
- Coverage follows subprocesses (`patch = ["subprocess"]`). Many script tests run the
  script the way it is used, as a subprocess. Without this, four scripts read 0% although
  their tests exist: `qa_run.py`, `spec_review_candidates.py`, `check_traceability.py` and
  `qa_lib/explore.py`. With it, the combined total is 98% today.
- The remaining untested script lines get tests (about 40 statements and 20 partial
  branches in eleven files; the largest gaps are `claude_guard.py` at 81% and
  `architecture_candidates.py` at 87%).
- The floor becomes 100% branch coverage over `tq` and `scripts` together, with only the
  `if __name__ == "__main__":` guard excluded, and a fitness test that fails if the
  coverage settings are loosened (ADR-18, proposed; it supersedes ADR-05's 90%).
- The docs that state the gate follow it: `CLAUDE.md`, `docs/team/profile.md`,
  `.claude/rules/testing.md`, `README.md`.
- No product behavior changes; `tq` is untouched.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is tooling: no observable behavior of `tq` changes, so the change sets
`skip_specs: true`.

## Impact

- `pyproject.toml` (`[tool.coverage.*]`), tests under `tests/unit/` for the scripts, and
  the four docs above. The test run gets about 2 seconds slower (21.3 s to 23.6 s for
  1401 tests).
- Backlog: completes B-26. B-28 (Stage 3) and the new B-29 and B-30 are untouched.
- Decision: ADR-05 sets the 90% floor on `src/tq`. Extending the gate to scripts, and the
  floor it enforces, outlives this change, so it is drafted as an ADR (see design).
