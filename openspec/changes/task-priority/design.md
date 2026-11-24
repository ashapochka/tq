# Design

## Context

Builds on `add-task-command` (package tree, layers and dependency rules as defined there). That change creates the `tasks` table at schema version 1 and the `Task` value object, and it is a prerequisite. See proposal.md for motivation.

## Goals / Non-Goals

**Goals:**
- One short option to set priority at add time, and a stored value that sorts most-urgent-first.
- A safe in-place upgrade of existing databases. This is the first schema change, so it also sets the pattern for later ones.

**Non-Goals:**
- Listing, sorting, or editing priority of existing tasks.
- Priority-dependent notification behavior.
- More than three levels.

## Decisions

### Three levels, stored as 1 / 2 / 3
`1 = high, 2 = medium, 3 = low`, stored as an integer with `CHECK (priority BETWEEN 1 AND 3)` and `NOT NULL DEFAULT 2`. Ascending order then means most urgent first, which is what an ordered view will want. Names are display and input only; the database holds numbers. Alternatives considered: text names in the column (sorts alphabetically, wrongly), a 1–5 scale (more choice than anyone uses), and a larger number meaning higher priority (then "priority 1" means least urgent, which contradicts everyday speech).

### Where the code goes
- `domain/priority.py` (new): an `IntEnum` `Priority` (`HIGH=1, MEDIUM=2, LOW=3`) and the pure function `parse_priority(text) -> Priority` raising `InvalidPriorityError` (a `TqError`) whose message lists the accepted values. An enum is justified because the three values are a closed set used by input, storage and display.
- `domain/task.py`: `Task` gains `priority: Priority`.
- `storage/task_store.py`: `add()` takes the priority and stores its number; a `_migrate()` step runs when the database is opened.
- `service.py`: `add_task(title, due_text, now, priority_text=None)`: parses the priority with the domain function and passes it on. The new parameter is last and optional so that existing callers are unaffected. Checks run in the order title, priority, due time.
- `cli.py`: adds `-p/--priority` taking exactly one value, and extends the confirmation line (`[high]` / `[low]`, nothing for medium).

No new abstraction beyond the enum. The accepted input table is a plain dictionary inside `parse_priority`.

### Option shape
`-p` takes exactly one value, so it can appear anywhere among the title words (`tq add -p h call dentist` works because `h` is consumed by the option and `call dentist` stays the title). Not supported on purpose: `-pp` repeated-flag counting (needs a remembered mapping) and inline markers such as `!` or `#1`, because an interactive bash expands `!` (history) and treats `#` as the start of a comment before the program sees them.

### Schema migration 1 to 2
`PRAGMA user_version` is read when the database opens. If it is 1, one transaction runs `ALTER TABLE tasks ADD COLUMN priority INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 3)` and then sets `user_version = 2`. Because SQLite DDL is transactional, an interrupt leaves version 1 untouched and the next open retries. A database with a version higher than the code knows is refused with a message saying a newer `tq` created it, so an older program never writes into a schema it does not understand. Migrations are plain numbered steps in a short list, not a framework.

### Test strategy
- **Unit:** `tests/unit/domain/test_priority.py` (table-driven over every accepted and rejected input), `tests/unit/storage/test_task_store_migration.py` (build a version 1 database by hand with fixture SQL, open it, assert the data and version; interrupt the migration with a failing statement and assert the version stays 1), and updates to the service and CLI unit tests.
- **Behavior:** one Gherkin scenario per spec scenario, in `tests/features/task_priority.feature`, same names as the spec.
- **End-to-end:** the installed `tq` against a database created by the earlier version's schema, and an add with each priority form.
- All lint, typing, coverage and architecture gates from `add-task-command` apply unchanged.

## Risks / Trade-offs

- [The first migration may be wrong and damage user data] → The migration is a single transaction, tested against a hand-built version 1 database, including the interrupted case; the database file is never rewritten, only altered.
- [`ALTER TABLE ... ADD COLUMN` with `CHECK` validates existing rows in newer SQLite versions] → Existing rows get the default 2, which satisfies the check; covered by the migration test.
- [Users expect `!!` or `#1` shortcuts] → Unsupported for shell reasons, documented in the README and in the error message for unknown values.
