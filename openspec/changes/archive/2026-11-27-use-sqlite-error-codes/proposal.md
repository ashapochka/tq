# Proposal

## Why

`storage/failures.py` recognizes the storage failures it turns into one-line messages
(read-only data, not a database, a busy database, a failed file) from SQLite's message
text, and `storage/connection.py` recognizes a refused switch to write-ahead-log mode by
the word "locked". Python 3.10 had no SQLite error codes on exceptions, so text was the
only way (ADR-16). The risk RK-02 records the cost: if a Python or SQLite upgrade changes
the wording, the user gets a traceback instead of QS-02's one-line refusal. Since
route-external-reads-through-storage, Python 3.11 is the floor (ADR-22), and 3.11 puts
`sqlite_errorcode` on every error SQLite raises. RK-02's review trigger ("when
`requires-python` rises to 3.11 or later") has fired, and backlog item B-65 names this
change.

## What Changes

- `storage/failures.py` recognizes each condition by SQLite's primary result code, the
  low 8 bits of `sqlite_errorcode` (so extended codes such as
  `SQLITE_READONLY_DIRECTORY` count as their primary code), not by message text. The
  mapping (design D2) keeps every message and every condition as it is today.
- `storage/connection.py` retries the switch to write-ahead-log mode on the busy and
  locked codes, not on the word "locked".
- An error that carries no code (one Python's `sqlite3` module raises itself, such as
  using a closed connection) is left alone, as every unrecognized error is today
  (ADR-16 rule 3).
- The 3.10 remarks go: the docstrings of `failures.py` and `connection.py`, and the one in
  `domain/digits.py`, which keeps its pieces for a reason that holds on 3.11 (the digit
  limit is a setting of the whole process).
- No spec, scenario, message, exit code or schema changes. The behavior and end-to-end
  suites pass without edits. One observable change (corrected during review): a damaged
  database file (`SQLITE_CORRUPT`, which Python raises as `DatabaseError`, not
  `OperationalError`) ended in a traceback, because the old text check only looked at
  `OperationalError`s. It now gets the one-line "could not be used" message, as
  failure-reporting's "Storage failures are reported in one line" already requires ("SHALL
  print no program traceback"). Whether a damaged file deserves its own advice is a
  wording change for a later spec change (B-68).
- Tests that build an SQLite error by hand give it a code; new unit tests show that the
  code, not the wording, decides.
- Docs: ADR-16 gets a dated consequence line; `.claude/rules/storage.md` gains the rule
  "recognize SQLite failures by code, never by message text"; RK-02 closes at archive with
  the change's commit (L-30).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a refactor: no observable behavior of `tq` changes, so the change sets
`skip_specs: true`.

## Impact

- Code: `src/tq/storage/failures.py`, `src/tq/storage/connection.py`,
  `src/tq/domain/digits.py` (docstring only).
- Tests: `tests/unit/storage/test_failures.py`, `tests/unit/storage/test_task_store_retry.py`,
  possibly a small helper in `tests/support/`. No feature file, step or end-to-end test
  changes.
- Docs: `docs/architecture/decisions/16-error-wording.md`, `.claude/rules/storage.md`,
  `docs/architecture/risks.md` (RK-02 closed at archive), `BACKLOG.md` (B-65 done).
- Backlog: B-65
- Decisions: none new. ADR-16's consequences foresaw the switch; the change records it
  there. No accepted decision is contradicted.
- No dependency, database or schema change.

## Assumptions

- Every failure that reaches `reported_as_tq_errors` for a condition storage names comes
  from SQLite itself and so carries a code. Checked on Python 3.11, 3.12 and 3.13 with
  SQLite 3.53.1, with real failures: a text file (26 `SQLITE_NOTADB`), a held write lock
  (5 `SQLITE_BUSY`), a read-only file (8 `SQLITE_READONLY`), an unreadable file and a
  read-only folder without a database (14 `SQLITE_CANTOPEN`), a read-only folder with a
  write-ahead-log database (1544 `SQLITE_READONLY_DIRECTORY`), a page limit reached
  (13 `SQLITE_FULL`). A `ProgrammingError` for a closed connection has no
  `sqlite_errorcode` attribute at all.
