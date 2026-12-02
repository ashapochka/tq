# Tasks

Backlog items: every group serves B-103.

## 1. Records (Lead)

- [x] 1.1 RK-01's mitigation gets the figures and the method of design "Method" and
  "Figures"; its trigger is unchanged.
- [x] 1.2 QS-06's measure gets the `tq watch --once` and `tq list` figures of 2026-12-02.
- [x] 1.3 Gate: `uv run python scripts/run_gates.py`.

## 2. Integration (Lead)

- [x] 2.1 Code review: the `code-reviewer` on the change's diff (records only), and its
  triaged findings.
- [x] 2.2 `/architect review check-hook-startup` stops by itself: no structural change.
- [x] 2.3 No `/qa` run: nothing a user can see changed (no code), so the QA pass has
  nothing to cover; the last full pass (close-spec-gaps, 193 of 193) stands.
