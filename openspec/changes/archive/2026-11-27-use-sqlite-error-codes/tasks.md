# Tasks

Backlog items for every task group: B-65. The test engineer writes the tests, the
software engineer the source; the Lead writes the docs and runs the mutation checks.

## 1. Recognize storage failures by SQLite's error codes

- [x] 1.0 Docs first (Lead), as design.md D7 says: ADR-16's dated consequence line and
  the `.claude/rules/storage.md` rule. Run: `uv run python scripts/run_gates.py`.
- [x] 1.1 Tests (test engineer), as design.md D5 says: the `coded` helper in
  `tests/support/sqlite_errors.py`; hand-built errors in `tests/unit/storage/test_failures.py`
  and `tests/unit/storage/test_task_store_retry.py` get their codes; new tests that a coded
  error with other wording is recognized (every row of D2, an extended code,
  `SQLITE_LOCKED`), that today's wording without a code is left alone, that a real full
  database is a failed file, that a closed connection's `ProgrammingError` is left alone,
  and that a busy-coded refusal without the word "locked" is retried. See each new test fail
  for the right reason (or, for the full-database and closed-connection tests, pass as
  boundary guards). Run: `uv run pytest tests/unit/storage`.
- [x] 1.2 Code (software engineer), as design.md D1 to D4 say: `primary_code` and
  `is_locked` in `src/tq/storage/failures.py`, the code mapping in `_recognized`, the retry
  in `src/tq/storage/connection.py`, the docstrings of `failures.py` and
  `src/tq/domain/digits.py`. Makes 1.1 pass with the behavior and end-to-end suites
  unedited. Run: `uv run python scripts/run_gates.py`.
- [x] 1.3 Run the four mutation checks of design.md D6, restoring each, and name the test
  that fails for each (Lead).

## 2. Verify

- [x] 2.1 Code review, UX review, QA, prompt audit (the rules file), and the architecture
  review if the candidates script prints a TRIGGER; triage the findings (Lead).
- [x] 2.2 Write `acceptance.md` and stop at G2 (Lead).
