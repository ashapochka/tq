# Tasks

## 1. Contract first: Gherkin features

- [x] 1.1 Write `tests/features/failure_reporting.feature` with one scenario per spec scenario of `failure-reporting` (4 storage scenarios, 2 closed-pipe scenarios), with the same names. Add the new scenarios to `task_completion.feature` ("A very long ID is an unknown ID for done", "More than 1000 IDs refused by done", "Exactly 1000 IDs accepted by done") and `task_removal.feature` (the two long-ID and the two more-than-1000 scenarios). Add the step definitions in `tests/support/`:
  - a read-only or not-creatable data location (`chmod` on a temporary folder; skip only when run as root, saying why);
  - a file of text in place of the database;
  - a write lock held by a second `sqlite3` connection, with `BUSY_TIMEOUT_SECONDS` shortened to 0.2 s by `monkeypatch`;
  - N active tasks seeded in one transaction;
  - a command with the IDs a to b;
  - a run whose standard output is a real `os.pipe()` with its read end closed.

  Run `uv run python scripts/check_traceability.py` (all names match) and `uv run pytest tests/features -k "failure or long_ID or 1000"`. Confirm every new scenario fails for the right reason: a traceback, a missing limit, or exit 120 and the stderr message.

## 2. Storage reports its failures (ADR-16 rules 3 and 4)

- [x] 2.1 Write `tests/unit/storage/test_failures.py` against a real SQLite in `tmp_path`:
  - each translated condition gives its class and message, naming the path, with the original error as `__cause__`: read-only folder, read-only file, text file, held lock with a 0.2 s timeout, and another `sqlite3.Error`;
  - a non-database exception passes through untouched;
  - a working store is unaffected (the decorator first planned here became a plain `with` block, see design.md);
  - `paths.data_directory` with a parent that may not be written raises `DataFolderNotCreatedError`.

  Run `uv run pytest tests/unit/storage/test_failures.py` and confirm it fails because `storage/failures.py` does not exist.
- [x] 2.2 Implement `src/tq/storage/failures.py`: the classes `DataNotWritableError`, `DataFolderNotCreatedError`, `NotADatabaseError`, `DatabaseBusyError` and `DatabaseFailedError`, all `TqError`; and the context manager `reported_as_tq_errors`. Run the body of `TaskStore.__init__` and every public method inside it, and to the `mkdir` in `paths.data_directory`. Rewrite the `Raises:` sections of `connection`, `task_store` and `paths` to name only these classes and the existing `DataDirectoryError` and `DatabaseVersionError`. Docstrings go in with the code. Run the unit tests above, then `uv run pytest tests/features/test_failure_reporting.py -k "location or database or busy"`, until both pass.

## 3. Task IDs: long IDs and the 1000 limit

- [x] 3.1 Write unit tests:
  - `rows.load_tasks` with IDs 2**63 and 2**63 - 1: both missing, no error;
  - 1000 IDs, queried in chunks;
  - `task_ids.check_id_count` at 1000 (accepted) and 1001 (`TooManyTaskIdsError`, message with the limit and the count);
  - `TaskService.complete_tasks`, `remove_tasks` and `restore_tasks` refuse 1001 IDs before any read (the store is untouched).

  Confirm they fail. Then implement `MAX_STORABLE_ID` and chunking in `storage/rows.py`, `MAX_IDS_PER_COMMAND` and `check_id_count` in `domain/task_ids.py`, `TooManyTaskIdsError` in `domain/errors.py`, and the calls in `service.py`. Run the unit tests, then `uv run pytest tests/features/test_task_completion.py tests/features/test_task_removal.py`, until they pass.

## 4. Closed output pipe

- [x] 4.1 Write `tests/unit/cli/test_exits.py`:
  - `finish` returns the code when stdout is fine;
  - it returns 141, with nothing on stderr, when the reader of a real `os.pipe()` is closed;
  - `run` returns 141 when `BrokenPipeError` is raised while printing.

  Confirm they fail. Implement `src/tq/cli/exits.py` and route `run()` through it, keeping `cli/__init__.py` at 200 lines or fewer. Add exit code 141 to the module docstring. Run the unit tests and `uv run pytest tests/features/test_failure_reporting.py -k pipe` until they pass.

## 5. End to end, fitness tests, docs

- [x] 5.1 Write `tests/e2e/test_failures_e2e.py` with the installed `tq` as a subprocess:
  - a read-only data location;
  - a corrupt file, unchanged byte for byte;
  - a lock held 6 s by a helper process against the real 5-second timeout;
  - `tq list | head -1` with 20 000 tasks (more than a pipe holds): stderr empty, exit 141;
    and with 200 tasks it ends normally with 0, since all of it fits in the pipe (see G2);
  - `tq done` with 1001 IDs.

  Each test checks that no `Traceback` appears. Run `uv run pytest tests/e2e/test_failures_e2e.py`.
- [x] 5.2 Add the B-22 and ADR-16 (c) fitness tests (design.md lists them) to `tests/unit/test_architecture.py`, or to a new `tests/unit/test_architecture_rules.py` if the first would pass 200 lines. Give each checker a sample-based test that shows it can fail. Run `uv run pytest tests/unit/test_architecture*.py`. The `Raises:` test must pass only because of task 2.2: confirm by checking the pre-change text in a sample.
- [x] 5.3 Update the docs and rules:
  - README Architecture: the package tree with `storage/failures.py` and `cli/exits.py`, the `errors.py` line ("input and task errors; storage errors live in `storage`", ADR-16), and the dependency sentence with `render` (B-25, since this edits the section);
  - `.claude/rules/storage.md`: "public storage functions raise `TqError` subclasses, never `sqlite3` or `OSError` (ADR-16)";
  - `.claude/rules/dates.md`: "errors carry the data for hints; command-specific hint text is added in `cli` (ADR-16); the existing due hints move there in the B-21 change".

  Run `uv run pytest tests/unit/test_readme_tree.py tests/unit/test_arch_docs.py`.
- [x] 5.4 In `BACKLOG.md`: re-trigger B-19 to "with B-21", and add ADR-16's tests (a) and (b) and the hint moves to B-21's item. The rest moves to CLOSE, because the defect log only accepts `fixed` with an archived change name, and B-18 must stay open while the four defects deferred to it are open: at close, mark D-01, D-02, D-03, D-07 and D-08 `fixed` (or `verified` after `/qa`) with `fixed-in: fix-database-errors`, and move B-18, B-22, B-24 and B-25 to Done. D-09 (the lock-timeout crash) is logged by the QA engineer in 6.4, since it owns the defect log (corrected during apply). Run `uv run pytest tests/unit/test_backlog.py tests/unit/test_qa_files.py`.

## 6. Integration

- [x] 6.1 Run every gate in `CLAUDE.md` and report exact counts.
- [x] 6.2 Run the `code-reviewer` agent on the change's diff (the change-lifecycle skill builds its input). Triage by the findings policy, fix the auto-fix findings, run the proposed mutations, and report the findings per class.
- [x] 6.3 Run `/architect review fix-database-errors` (it stops by itself without a TRIGGER; new modules under `src/tq` will trigger it) and report it.
- [x] 6.4 Run `/qa fix-database-errors`. The QA engineer verifies D-01, D-02, D-03, D-07, D-08 and D-09 as fixed, and the full pack runs. Report the exact results.
- [x] 6.5 Harvest the costs, then write `acceptance.md` as this change's G2, with ADR-16 under "Decisions for you".
