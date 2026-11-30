# Tasks

Backlog items: groups 1 to 3 serve B-75; group 4 serves B-82 and B-83; group 5 serves all
three. Groups 1, 3 and 4 have one test-engineer run each and touch different files, so they
run at the same time; group 2 runs after group 1 (it uses group 1's end-to-end helpers).
All groups change tests only: the Lead runs their mutations.

## 1. End-to-end cuts, first half, and the shared helpers (test engineer; Lead mutations)

- [x] 1.1 Tests, as design.md D2 says: C-F08's helpers (corrected during VERIFY: in
  `tests/support/e2e_helpers.py`); C-F01's
  cuts in the four files below; C-F05's cut; C-F06's delete in `test_add_e2e.py`; C-F07 where
  these files set up with `tq add`.
  - Tests: `tests/e2e/conftest.py`, `tests/e2e/test_add_e2e.py`,
    `tests/e2e/test_flexible_due_e2e.py`, `tests/e2e/test_priority_e2e.py`,
    `tests/e2e/test_command_line_e2e.py`.
  - Reuse: `configured_settings` from `tests/support/configuration.py`; `seed_active_tasks`
    from `tests/support/steps_failures.py`; the fixtures of `tests/e2e/conftest.py`.
  - Design: D2.
  - Signatures: `stored_tasks(data_home: Path)`, `schema_version(data_home: Path) -> int`,
    `start_tq(...)` in `tests/e2e/conftest.py`.
  - Red: passes by design; mutations from the cuts file (C-F01 per file, C-F08's
    `database_file` mutation).
  - Run: `uv run pytest tests/e2e -q --tb=line -rf`.

## 2. End-to-end cuts, second half (test engineer; Lead mutations)

- [x] 2.1 Tests, as D2 says: C-F01's cuts in the three files below, C-F06's
  `assert listings`, C-F07 where they set up with `tq add`, C-F09's comment; the group-1
  helpers used where these files read the database.
  - Tests: `tests/e2e/test_list_e2e.py`, `tests/e2e/test_done_rm_e2e.py`,
    `tests/e2e/test_failures_e2e.py`, `tests/support/steps_failures.py`.
  - Reuse: group 1's helpers; `seed_active_tasks`.
  - Design: D2.
  - Signatures: as group 1.
  - Red: passes by design; mutations from the cuts file.
  - Run: `uv run pytest tests/e2e -q --tb=line -rf`.

## 3. `test_cli.py` copies (test engineer; Lead mutations)

- [x] 3.1 Tests, as D3 says.
  - Tests: `tests/unit/test_cli.py`.
  - Reuse: the feature files under `tests/features/` and their step modules in
    `tests/support/` (read only), to find each one-for-one scenario.
  - Design: D3.
  - Signatures: none new.
  - Red: passes by design; one mutation in `src/tq/` per cut, caught by the scenario that
    keeps the check.
  - Run: `uv run pytest tests/unit/test_cli.py tests/features -q --tb=line -rf`.

## 4. Guard tables and weak tests (test engineer; Lead mutations)

- [x] 4.1 Tests, as D4 says.
  - Tests: `tests/unit/test_guard_makers.py`, `tests/unit/test_claude_guard.py`,
    `tests/unit/test_guard_search.py`, `tests/unit/qa/test_sandbox.py`.
  - Reuse: each file's own tables and helpers.
  - Design: D4.
  - Signatures: none new; `tq.storage.schema`'s current-version constant (read its name).
  - Red: passes by design; the strengthened rows (B-F09, B-F14, A-F12) are red under the
    mutations the cuts file gives, which survive today.
  - Run: `uv run pytest tests/unit/test_guard_makers.py tests/unit/test_claude_guard.py tests/unit/test_guard_search.py tests/unit/qa/test_sandbox.py -q --tb=line -rf`.

## 5. The rule and the records (Lead)

- [x] 5.1 The layer rule in `.claude/rules/testing.md` (D1). Run:
  `uv run python scripts/run_gates.py`.
