# Design

## Interview

None held. The backlog item (B-65), RK-02's mitigation and ADR-16's consequences already
say what to do; the scope is the user's, from the PROPOSE interview of
route-external-reads-through-storage, where they split this work into its own change.
Nothing left would change the proposal.

## Context

`failures._recognized` lowers `str(error)` and looks for words: "readonly", "unable to
open", "not a database", "locked", "busy", "disk i/o error", "disk is full",
"malformed". `connection._enable_write_ahead_log` looks for "locked". Since Python 3.11,
`sqlite3.Error` raised by SQLite carries `sqlite_errorcode` (an int, possibly an extended
code) and `sqlite_errorname`, and the `sqlite3` module has the `SQLITE_*` constants. An
error the `sqlite3` module raises itself (`ProgrammingError` for a closed connection), or
one built by hand, has no `sqlite_errorcode` attribute.

## Decisions

### D1 Two public helpers in `failures.py`

```python
def primary_code(error: sqlite3.Error) -> int | None:
    """Return SQLite's primary result code for the failure, or None if it carries none.

    An extended code, such as ``SQLITE_READONLY_DIRECTORY``, keeps its primary code in its
    low 8 bits. An error that Python's ``sqlite3`` module raises itself (such as using a
    closed connection) has no code.
    """
    code: int | None = getattr(error, "sqlite_errorcode", None)
    return None if code is None else code & 0xFF


def is_locked(error: sqlite3.Error) -> bool:
    """Tell whether SQLite refused because another connection holds a lock."""
    return primary_code(error) in _LOCKED
```

Each has two uses: `primary_code` serves `_recognized` and `is_locked`; `is_locked`
serves `_recognized` (the busy row of D2) and `connection._enable_write_ahead_log` (D3).
`getattr` with a default, because the attribute is missing (not `None`) on errors SQLite
did not raise. The annotated assignment keeps mypy strict from reporting a returned `Any`.
`0xFF` is written once, with the docstring saying why.

### D2 The mapping in `_recognized`

Module constants, each with a docstring line:

```python
_LOCKED = frozenset({sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED})
_FAILED_FILE = frozenset(
    {sqlite3.SQLITE_IOERR, sqlite3.SQLITE_FULL, sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_CANTOPEN},
)  # corrected during review: SQLITE_CANTOPEN added (code review F-03)
```

`_FAILED_FILE` replaces `_FAILED_INPUT_OUTPUT`. In order, as today:

| Primary code | Condition | Error raised | Today's words it replaces |
|---|---|---|---|
| `SQLITE_READONLY` (8) | read-only file or folder | `DataNotWritableError(database.parent)` | "readonly" |
| `SQLITE_CANTOPEN` (14) and not `_may_write(database)` | no permission | `DataNotWritableError(database.parent)` | "unable to open" without write permission |
| `SQLITE_NOTADB` (26) | not an SQLite file | `NotADatabaseError(database, settings.command)` | "not a database" |
| `SQLITE_BUSY` (5), `SQLITE_LOCKED` (6), via `is_locked(error)` | lock held past the timeout | `DatabaseBusyError(database, settings.busy_timeout_seconds)` | "locked", "busy" |
| `SQLITE_IOERR` (10), `SQLITE_FULL` (13), `SQLITE_CORRUPT` (11), `SQLITE_CANTOPEN` (14) with permission | the file could not be used | `DatabaseFailedError(database, str(error))` | "disk i/o error", "disk is full", "malformed", "unable to open" |
| anything else, or no code | a bug in tq | `None` (left alone) | |

The `isinstance` checks on the exception class go: the code says it all.

Corrected during review (code review F-01 and F-03, UX F-01):
- Python raises `SQLITE_CORRUPT` as `DatabaseError`, so the old "malformed" words, checked
  only on `OperationalError`, never matched a real damaged file: it ended in a traceback,
  against failure-reporting's "SHALL print no program traceback". The `SQLITE_CORRUPT` row
  is a fix of that gap, not "as today".
- `SQLITE_CANTOPEN` joins `_FAILED_FILE`, and the last branch is `if code in
  _FAILED_FILE:`. The constant's docstring: "Result codes for a file SQLite could not
  open, read or write. ``_recognized`` checks the no-permission open failure first, as
  not writable." The table's order is what sends the no-permission case to
  `DataNotWritableError`.

Every message text stays as it is; `DatabaseFailedError` still quotes SQLite's own
description.

### D3 `connection._enable_write_ahead_log`

```python
        except sqlite3.OperationalError as error:
            if not is_locked(error) or time.monotonic() >= give_up_at:
                raise
```

with `from tq.storage.failures import is_locked`. Its docstring keeps "database is locked"
as the example of what SQLite says, and says the retry is decided by the busy and locked
codes.

### D4 Docstrings

- `failures.py` module docstring: replace the 3.10 paragraph with "Conditions are
  recognized by SQLite's result code (``primary_code``), never by its message text, which
  may change between versions (ADR-16)."
- `domain/digits.py` module docstring: the last sentence becomes "The limit is a setting
  of the whole process (``sys.set_int_max_str_digits``), which tq should not change for
  everything else running in it; arithmetic is not limited, so pieces always work."
- `connection.open_connection` docstring is unchanged (it names no wording).

### D5 Tests (test engineer)

- A helper that builds an SQLite error with a code, for the cases no real failure can
  produce cheaply (input/output error, a lock refused at the WAL switch):
  `tests/support/sqlite_errors.py`,
  `def coded(kind: type[sqlite3.Error], message: str, code: int) -> sqlite3.Error`, setting
  `sqlite_errorcode` and `sqlite_errorname` on the instance (instances accept them).
- `test_failures.py`:
  - Hand-built errors in existing tests get their code (`coded(...)`), keeping their
    assertions.
  - New, red now: each row of D2 is recognized from a coded error whose message holds none
    of today's words (for example `coded(sqlite3.OperationalError, "something else", 5)`),
    including an extended code (`SQLITE_READONLY_DIRECTORY`, 1544) and `SQLITE_LOCKED`.
  - New, red now: an error with today's words but no code (`OperationalError("database is
    locked")`, `DatabaseError("file is not a database")`) is left alone.
  - New: a real full database (`PRAGMA max_page_count` reached) is a `DatabaseFailedError`
    with "full" in its message. It passes now; a mutation dropping `SQLITE_FULL` must fail
    it.
  - New: a `ProgrammingError` from a closed connection is left alone.
  - The real-failure tests (read-only folder and file, text file, held lock, unreadable
    file) stay as they are.
- Corrected during review (code review F-01, F-02): the "malformed" row of
  `test_named_input_output_failures_are_reported` raises `sqlite3.DatabaseError`, as
  SQLite does; a real damaged-page test (a table over several pages, bytes of a page after
  page 1 overwritten, then a query) expects `DatabaseFailedError` with "malformed" in the
  message; the real full-database test matches SQLite's own detail ("database or disk is
  full"), not a word that the path also holds.
- `test_task_store_retry.py`: `LockedOnWal` raises a coded error (`SQLITE_BUSY` by
  default, `SQLITE_IOERR` for the "not retried" test). New, red now: a refusal coded
  `SQLITE_BUSY` whose message does not say "locked" is retried. The "gives up" test asserts
  the cause's code instead of the word "locked".

### D6 Mutation checks (Lead, after green)

1. Drop `& 0xFF` in `primary_code`: the extended-code test and the real read-only-folder
   test with a write-ahead-log database fail.
2. Remove `SQLITE_LOCKED` from `_LOCKED`: the `SQLITE_LOCKED` test fails.
3. Remove `SQLITE_FULL` from `_FAILED_FILE`: the real full-database test fails.
4. Make `is_locked` return `True`: the "not retried" test fails.

### D7 Docs (Lead)

- ADR-16, Consequences, a dated line: "2026-11-27, use-sqlite-error-codes: storage
  recognizes the conditions by SQLite's primary result code (`failures.primary_code`),
  not by message text; an error without a code is left alone (rule 3). RK-02 closed."
- `.claude/rules/storage.md`: after the WAL retry line, "Recognize an SQLite failure by
  its result code (`failures.primary_code`, `failures.is_locked`), never by its message
  text, which can change between versions (ADR-16)."
- At CLOSE: RK-02 `status: closed` with the commit (L-30); B-65 to Done.

## Package tree

No file is added under `src/`. One test helper may be added under `tests/support/`; the
README tree does not list test helpers.

## Test strategy

Unit tests only (storage): the behavior and end-to-end suites already cover every
message and stay unedited, and must pass as they are. Coverage stays at 100% branches
(the gate's floor). Lint and types: ruff (check and format, `--no-cache`) and mypy strict,
on the source and the scripts, through the gate command.

## Estimate

Counts: 1 task group (Lead docs first, then one maker pair: test engineer then software
engineer); 2 maker runs; about 10 files (3 source, 3 tests, 4 docs); no scenario
added or changed; 2 new public functions; reviewers: code, UX (`failures.py` is a
user-visible text path; the wording does not change), QA (haiku / high, first run of its
trial), prompt audit (`.claude/rules/storage.md`), architecture only if the candidates
script prints a TRIGGER (not expected).

Size: **small** (one maker pair, about 10 files, no decision draft).

Comparable changes: add-repository-map (3 groups, 7 files, 7.75 USD), gate-script-coverage
(3 groups, 22 files, 10.57 USD). Range: 7 to 13 USD (above add-repository-map for the
maker pair and the UX and prompt-audit runs); 25 to 60 minutes from G1 to G2.

## Risks

- **This change, likelihood low, impact low:** a recognized condition reaches storage
  without a code and now shows a traceback instead of a message. Mitigation: the real
  failure tests produce each condition with SQLite and stay unedited; the probe in the
  proposal's Assumptions found a code on every real failure.
- **This change, likelihood low, impact low:** an extended code is compared unmasked and
  missed. Mitigation: `primary_code` masks in one place; the extended-code test and
  mutation 1.
- **RK-02 (existing):** closed by this change. No new register entry.
