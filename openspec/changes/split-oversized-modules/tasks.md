# Tasks

## 1. Contract first: the size limit and the README tree

- [x] 1.1 Add `test_modules_stay_within_the_size_limit` to `tests/unit/test_architecture.py` (every `.py` under `src/tq/` at most 200 lines; the failure lists offenders with line counts). Run `uv run pytest tests/unit/test_architecture.py` and confirm it fails naming exactly `cli.py` (203) and `storage/task_store.py` (242).
- [x] 1.2 Edit the README "Architecture" tree and dependency text to the layout in design.md. Run `uv run pytest tests/unit/test_readme_tree.py` and confirm it fails for the right reason: the new files are listed but missing from `src/`, and `cli.py` is no longer listed but exists.

## 2. Split storage

- [x] 2.1 Create `src/tq/storage/connection.py` and `src/tq/storage/schema.py` per design.md, slim `task_store.py` to the `TaskStore` class and epoch helpers, with docstrings moved along. Update only the import paths and patch targets in `tests/unit/storage/test_task_store_migration.py`, `tests/unit/storage/test_task_store_retry.py` and `tests/support/crash_writer.py`. Run `uv run pytest tests/unit/storage tests/e2e -q` and confirm it passes.
- [x] 2.2 Mutation-check three moved behaviors, restoring each: remove the retry in the write-ahead-log switch (the retry test must fail), make `transaction` skip the rollback (a crash or error test must fail), and make a failed schema step leave the connection open (the leak test must fail). Name the failing test for each.
- [x] 2.3 Confirm every storage module is at most 200 lines and `uv run pytest tests/unit/test_architecture.py -q` no longer names `task_store.py`.

## 3. Split cli

- [x] 3.1 Convert `src/tq/cli.py` into the package `src/tq/cli/` (`__init__.py`, `parsers.py`) per design.md, using `git mv` so history follows. Run `uv run pytest tests/unit/test_cli.py tests/features -q` and confirm it passes; run `uv run tq --help` and `uv run tq list --help` in a throwaway data directory and confirm the same text as before.
- [x] 3.2 Confirm `uv run pytest tests/unit/test_architecture.py tests/unit/test_readme_tree.py -q` passes, and that `cli/` modules respect the layer rules (no `sqlite3`, no `tq.storage`).

## 4. Integration

- [x] 4.1 Run `uv run pytest --cov -q` and confirm the same test count as before the change (823) and 100% branch coverage. Copy the real database and its WAL files to a temporary directory and run `XDG_DATA_HOME=<tmp> uv run tq list` there; confirm both tasks print and the real file is untouched.
- [x] 4.2 Update `.claude/rules/architecture.md` to say the limit is 200 lines and that a test enforces it.
- [x] 4.3 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov`, the traceability script, `openspec validate --all --strict`. Report exact counts.

## Workflow follow-up

- Commit when asked, then at archive: move B-12 to Done with `closed: change split-oversized-modules`, then archive (no spec sync) and commit.
- Next: `add-done-and-rm`, which closes B-06.
