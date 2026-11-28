# Tasks

Backlog items for every task group: B-46, B-36. The test engineer writes the tests; the
software engineer the scripts of group 1; the Lead the guard and gate scripts of group 2,
the docs, and the mutation checks.

## 1. Review diff path filter and a harvest that finishes (software engineer)

- [x] 1.1 Tests (test engineer), as design.md D1 and D2 say: in
  `tests/unit/test_review_diff.py`, `full` and `since` with paths limit the diff and its
  counts to them, leave `openspec/changes` out, and `full`'s snapshot is the whole tree;
  a path matching nothing gives `0 files, +0 -0`; in `tests/unit/test_agent_costs.py`, a
  failed ledger write and a failed work-records write each print D2's line and exit 3,
  with no traceback. See each fail for the right reason. Run:
  `uv run pytest tests/unit/test_review_diff.py tests/unit/test_agent_costs.py`.
- [x] 1.2 Code (software engineer), as D1 and D2 say, in `scripts/review_diff.py` and
  `scripts/agent_costs.py`. Makes 1.1 pass. Run: `uv run python scripts/run_gates.py`.

## 2. Guard and gate script fixes (Lead)

- [x] 2.1 Tests (test engineer), as design.md D3 to D7 say: D3's example table and the ruff
  forms of D4 (allowed on lane paths, refused with no path, a path outside the lane, the
  lane root, a protected script, `--unsafe-fixes`, another option) in
  `tests/unit/test_guard_makers.py`; D5's extension cases there too; D6 in
  `tests/unit/test_run_gates.py`; D7 in `tests/unit/test_lane_fingerprint.py`. See each
  fail for the right reason, or, for D5, pass as boundary guards that fail under D5's
  mutation. Run: `uv run pytest tests/unit/test_guard_makers.py tests/unit/test_run_gates.py
  tests/unit/test_lane_fingerprint.py`.
- [x] 2.2 Code (Lead), as D3 to D7 say, in `scripts/guard_shell.py`,
  `scripts/guard_makers.py`, `scripts/guard_moves.py`, `scripts/run_gates.py` and
  `scripts/lane_fingerprint.py`. Makes 2.1 pass. Run: `uv run python scripts/run_gates.py`.
- [x] 2.3 Run D5's mutation, restore it, and name the test that fails (Lead).

## 3. Records checks and docs (Lead)

- [x] 3.1 Tests (test engineer, in the same run as 1.1), as design.md D8 to D10 say: the
  exact-list estimates test in `tests/unit/test_team_docs.py`; the new
  `tests/unit/test_plan.py`; the defect-link checks in `tests/unit/test_qa_files.py`, with
  their sample tests seen failing against the checker before it changes. Run:
  `uv run pytest tests/unit/test_team_docs.py tests/unit/test_plan.py tests/unit/test_qa_files.py`.
- [x] 3.2 Run the mutations of D8 (drop each `_is_date` guard) and D9 (break the
  checker's matching), restoring each, and name the test that fails (Lead).
- [x] 3.3 Docs (Lead), as D11 says: the lifecycle, the profile, `qa/README.md`,
  `STRUCTURE.md`. Run: `uv run python scripts/run_gates.py`.

## 4. Verify

- [x] 4.1 Code review, prompt audit (the lifecycle, the profile and `qa/README.md`), QA, and
  the architecture review if the candidates script prints a TRIGGER; triage the findings
  (Lead).
- [x] 4.2 Write `acceptance.md` and stop at G2 (Lead).
