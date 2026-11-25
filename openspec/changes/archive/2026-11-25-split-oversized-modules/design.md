# Design

## Context

See proposal.md for motivation. Measured sizes: `task_store.py` 242 lines, `cli.py` 203, every other module 133 or fewer. Verified references to what will move:

- `pyproject.toml` entry point: `tq.cli:run`. Tests call `cli.main(...)` and `cli.run()` and patch nothing inside `tq.cli`.
- `tq.service` imports `TaskStore` from `tq.storage.task_store`. `tests/unit/storage/*` import `TaskStore` and `DatabaseVersionError` from there too.
- Three places patch the module attribute `task_store.sqlite3.connect` (`tests/support/crash_writer.py`, `test_task_store_migration.py`, `test_task_store_retry.py`), and the retry test sets `task_store.BUSY_TIMEOUT_SECONDS`. Those names live in the code that moves.
- The architecture test already treats a layer as either a module or a package (`_modules`), so a `cli/` package and extra `storage/` modules need no change to the layering checks.
- `tests/unit/test_readme_tree.py` requires the README tree to list exactly the files under `src/tq/`.

## Goals / Non-Goals

**Goals:**
- Every module at or under 200 lines, and a test that keeps it so.
- Room for `done` and `rm` without another split.
- Identical behavior, shown by the whole existing suite, not by new tests of the moved code.

**Non-Goals:**
- New behavior, new schema version, or renaming public names.
- Splitting `due/` (already small modules) or anything else under the limit.

## Decisions

**`cli` becomes a package, not a sibling module.** `cli/__init__.py` keeps `run`, `main`, `_dispatch` and the command handlers (about 140 lines); `cli/parsers.py` takes the four parser builders and `split_at_double_dash` (about 85 lines, which will grow by about 30 with the next change). Alternative rejected: `cli.py` beside `cli_parsers.py`, because the layer is named `cli` in the README, in the architecture rules and in the layering test, and a package keeps one name for it. The functions that cross the module boundary lose their leading underscore (`add_parser`, `when_parser`, `list_parser`, `top_parser`, `split_at_double_dash`); their docstrings move with them.

**`storage` splits by reason to change, one-way imports.**

```
task_store.py  --> schema.py  --> connection.py
   TaskStore        versions,        open_connection (WAL + retry + synchronous),
   add/all/close    tables,          transaction
                    migrations
```

- `connection.py`: `BUSY_TIMEOUT_SECONDS`, the retry pause, `open_connection(db_path)` (connect, switch to WAL with the retry loop, set synchronous FULL; closes the connection itself if it fails) and the `transaction(connection)` context manager (`BEGIN IMMEDIATE`, commit, rollback on any exception including Ctrl-C).
- `schema.py`: `SCHEMA_VERSION`, the create statement, the migration list, `DatabaseVersionError` and `ensure_schema(connection)` (one transaction that reads the version first).
- `task_store.py`: `TaskStore.__init__` calls `open_connection` then `ensure_schema`, closing the connection if the second fails (the existing "never leak a connection" behavior), and keeps `add`, `all_tasks`, `close` and the epoch helpers.
- The module-level functions replace private methods (`_transaction`, `_ensure_schema`, `_enable_write_ahead_log`); no class and no abstraction is added.

**Moved names in tests change import path only.** `DatabaseVersionError` is imported from `tq.storage.schema`; the `sqlite3.connect` patches and the `BUSY_TIMEOUT_SECONDS` patch point at `tq.storage.connection`. No assertion, scenario or feature file changes. This is a refactor of where code lives, not of the contract, so the "never edit a scenario" rule is untouched.

**The size limit becomes a test.** `test_architecture.py` gains `test_modules_stay_within_the_size_limit`: every `.py` under `src/tq/` has at most 200 lines, and the failure lists each offender with its line count. The rule text in `.claude/rules/architecture.md` changes from "about 200 lines or less" to "200 lines or less" with a pointer to the test. It is written first and must fail on `cli.py` (203) and `task_store.py` (242).

**README tree first.** The README tree is edited to the target layout before any code moves, so `test_readme_tree` fails for the right reason (new files missing from `src/`, old ones listed) and goes green only when the code matches.

**Test strategy per layer.** Unit: the new size test and the README tree test drive the change; the existing storage and cli unit tests, unchanged in assertions, are the safety net. Behavior (Gherkin) and end-to-end: unchanged and must stay green, because they exercise `tq` as a user does (including the crash and concurrency scenarios, which touch the moved transaction and connection code). Proof that the moved safety behaviors still work is by mutation: remove the write-ahead-log retry, the rollback on error, and the close-on-failed-open, and confirm a named existing test fails for each; then restore.

**Tools and gates.** ruff check and format (style and docstrings on `src/`), mypy strict on `src/` (the moved code must type-check as before), pytest with the 90% floor (the suite is at 100% branch coverage today; moved code must stay covered), the traceability script and `openspec validate --strict` (unchanged). No new dependency.

**Package tree after the change.** Only the two areas differ from the README today:

```
cli/              PRESENTATION
  __init__.py       run, main, command handlers
  parsers.py        argument parsers, splitting at --
storage/          PERSISTENCE
  paths.py          (unchanged)
  connection.py     open a connection safely; the write transaction
  schema.py         version, tables, migrations
  task_store.py     TaskStore: add, all_tasks, close
```

Dependency rules do not change; the layering test covers the new modules because it reads each layer's whole folder.

**Real-database check.** The moved code runs against a copy of the real database, never the real file: copy `tq.db` and its WAL files to a temporary directory and run `tq list` there. This exercises opening and the schema check on real data, with no write to your database.

## Risks / Trade-offs

- [A behavior silently dropped in the move, such as the retry loop or the rollback] -> mutation checks on each, plus the unchanged concurrency, crash and migration tests and 100% branch coverage.
- [A patch target missed, so a test passes without testing anything] -> run each edited test once with its moved behavior broken and confirm it fails.
- [A circular import between `schema` and `connection`] -> imports run one way only; `connection` imports nothing from the package.
- [`from tq import cli` or the entry point breaks] -> the unit tests call both; also run the installed `tq --help` and the e2e suite.
- [200 is stricter than "about 200"] -> deliberate: a limit that is not checked drifted twice already; the rule text changes with it.
