# Proposal

## Why

Two modules are over the project's own size limit ("about 200 lines or less"): `src/tq/storage/task_store.py` at 242 lines and `src/tq/cli.py` at 203. The limit is only prose today, so nothing flagged either one. The next change, `done` and `rm`, adds a command and two store methods, which would take them to roughly 280 and 300 lines. Backlog item B-12 ("`cli.py` is at the module size limit", trigger "before adding another command to `cli.py`") has fired, and `task_store.py` is a second case not yet recorded.

## What Changes

- Turn `src/tq/cli.py` into a package `src/tq/cli/`: `__init__.py` keeps `run`, `main` and the command handlers, and a new `parsers.py` holds the argument parsers and the `--` splitting. The entry point `tq.cli:run` and `from tq import cli` keep working.
- Split `src/tq/storage/task_store.py` into three modules: `connection.py` (open a connection with write-ahead-log mode, full synchronization and the retry on a locked switch; the write transaction), `schema.py` (schema version, table creation, migrations, the newer-version refusal) and a slimmer `task_store.py` (the `TaskStore` class and the epoch helpers).
- Add a unit test to `tests/unit/test_architecture.py` that fails when any module under `src/tq/` is longer than 200 lines, so the limit is checked, not remembered. It is written first and fails on the two modules above.
- Update the README tree and the sentence in `.claude/rules/architecture.md` that states the limit.
- No behavior change: no specs change, no scenario changes, no new commands, no schema change. Existing tests keep their assertions; only imports and patch targets of the moved names change in a few unit tests and one test helper.
- Closes backlog item B-12.
- Out of scope: `done` and `rm` (a later change), function-length checks, splitting any module under the limit.

## Capabilities

### New Capabilities
<!-- None: a refactor with no spec-level behavior change. The change sets skip_specs: true. -->

### Modified Capabilities
<!-- None. -->

## Impact

- Moved code: `src/tq/cli.py` becomes `src/tq/cli/{__init__,parsers}.py`; `src/tq/storage/task_store.py` is split into `connection.py`, `schema.py` and `task_store.py`.
- Tests: `tests/unit/test_architecture.py` (new size test), and import paths or patch targets in `tests/unit/storage/test_task_store_migration.py`, `tests/unit/storage/test_task_store_retry.py` and `tests/support/crash_writer.py`.
- Docs: README tree and dependency text, `.claude/rules/architecture.md`.
- No dependencies, no database change, no product behavior change.
