# ADR-16 Error messages do not depend on the command; command-line hints are added in `cli`
- status: accepted
- date: 2026-11-26
- origin: fix-database-errors

## Context

Every `TqError` carries the whole sentence the user sees, written where the error is
raised, and `cli` prints it as is (`print(f"{COMMAND_NAME}: {error}", ...)`). Some of
these sentences describe the command line, even in layers that cannot know which command
is running:

- `TaskInBinError` in `domain/errors.py` imports `COMMAND_NAME` and appends
  `"{COMMAND_NAME} restore {task_id}"`.
- `due/resolve.py` appends `"--due today 17:00"`.
- `service.check_due_text` appends "put the title first, or write -- after the due
  time". `cli` also uses it for `when`, so `tq when` gets advice about `add` (B-21).

`fix-database-errors` adds user-facing errors for storage failures: the data location
cannot be written or created, the file is not a tq database, and the database stays busy
past `BUSY_TIMEOUT_SECONDS` (5 s, ADR-02). `cli` may not import `sqlite3` or `tq.storage`
(ADR-04), so these failures must become `TqError` subclasses inside `storage`. Today the
docstring contracts of `open_connection`, `TaskStore.__init__`, `add` and `all_tasks` name
`sqlite3.OperationalError` and `sqlite3.IntegrityError`, exceptions the layer above cannot
name. The first architecture audit (H-01) traced the traceback defects D-02, D-03 and the
lock-timeout crash to this.

Drivers: readable for the reviewer, predictable behavior, testable without the machine.
The constraint is ADR-04's import rules.

## Decision

1. A message raised in `domain`, `storage` or `service` is a complete sentence that is true
   whatever command is running. It may name the program, the data, the user's input and
   the environment (such as `XDG_DATA_HOME`). It does not name a subcommand, an option or
   command-line syntax.
2. A hint that depends on the command is added in `cli`, the only layer that knows the
   command. The exception carries the data the hint needs as attributes (such as
   `TaskInBinError.ids`). `cli` catches the specific `domain` subclass in the handler for
   which the hint is true, and the hint text is built by a pure function in `render`.
3. `storage` turns backend failures (`sqlite3.Error`, `OSError`) into `TqError` subclasses
   at its public functions and methods. It uses `raise ... from error`, so the original
   cause stays available, and it matches only the conditions it can name; anything else is
   left alone. The `Raises:` sections of storage's public docstrings name these subclasses,
   not `sqlite3` or `OSError`.
4. A `TqError` subclass lives in the layer whose concept it names. Errors about input and
   tasks live in `domain/errors.py`. Errors about the data location, the database file and
   locking live in `storage`. `cli` reports all of them through the `TqError` base and
   never needs a storage type, because rule 1 means a storage message never needs a
   command hint.
5. Moving wording does not change any wording the specs define. Wording changes, such as
   the `when` hint from B-21, go through their own spec change.

## Options considered

| Option | Why not |
|---|---|
| Keep full sentences at the raise site, including command-line wording (current choice) | `domain` and `service` keep producing hints that are false for some commands (the `when` case, B-21), and `domain` keeps importing the command name; each new command that reuses a check can inherit wrong advice |
| Errors carry only structured data; `cli` or `render` words every error | Every message moves away from the code that knows why it failed, and `cli` needs a type switch over every `TqError` subclass, which for storage errors needs `tq.storage` types (forbidden by ADR-04) or storage classes moved into `domain`; more code for the reviewer and no gain for messages that are already independent of the command |
| Storage error classes in `domain/errors.py` | `domain` would name storage conditions such as the database file, locking and a busy timeout; the only gain, catching them by type in `cli`, is not needed under rule 4 |

## Consequences

- Rules 3 and 4 are applied by `fix-database-errors`: storage translates its failures and
  its contracts name only `TqError` subclasses. A fitness test checks that no `Raises:`
  section under `tq.storage` names `sqlite3.` or `OSError`.
- Rules 1 and 2 were applied by settle-add-and-due-behavior (B-21). It moved the `restore`
  hint, the `--due today 17:00` hint and the title-first hint into `cli`, with their text
  built in `render`. The exceptions carry the data the hints need
  (`TaskInBinError.ids`, `DefaultTimePassedError.default_time`,
  `PartlyRecognizedDueError.understood`).
- Amended by settle-add-and-due-behavior: the fitness test checks the strings, not the
  imports. Imports of `COMMAND_NAME` stay allowed, because rule 1 lets a message name the
  program (trial audit H-02). The test in `tests/shared/unit/test_architecture_rules.py` reads every
  non-docstring string under `tq.domain`, `tq.service` and `tq.storage`. It refuses a command
  named after the program, whether through `{COMMAND_NAME}` or literally, and an option or a
  bare `--`.
- `.claude/rules/storage.md` gains: public storage functions raise `TqError` subclasses,
  never `sqlite3` or `OSError`. `.claude/rules/dates.md` changes "Errors carry user-facing
  hints" to "errors carry the data for hints; command-specific hint text is added in `cli`".
- Python 3.10 is the minimum, so the busy and read-only conditions are recognized from the
  exception text, as `connection._enable_write_ahead_log` already does with `"locked"`. A
  condition that is not matched still surfaces as a traceback rather than as a misleading
  message.
- The README line saying `errors.py` holds every `TqError` subclass (B-25) becomes "input
  and task errors; storage errors live in `storage`".
- 2026-11-27: the floor is Python 3.11 (ADR-22), which gives SQLite error codes; the switch
  from message text to codes is B-65.
- 2026-11-27, use-sqlite-error-codes: storage recognizes the conditions by SQLite's
  primary result code (`failures.primary_code`, `failures.is_locked`), not by message
  text; an error without a code is left alone (rule 3). RK-02 closed. A damaged file
  (`SQLITE_CORRUPT`, raised as `DatabaseError`), which the old text check missed and left
  as a traceback, is now reported in one line.
- Rule 2 amended by ADR-25 (reopen-and-purge): a hint that only one command uses may be
  built by a pure function in that command's own `cli` module instead of in `render`.
