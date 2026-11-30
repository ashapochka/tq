# Tasks

Backlog items: every group serves B-68, B-71 and B-85.

The test engineer writes the tests, the software engineer the source, and the Lead the
docs and configuration. Every `Run:` line uses `-q --tb=line -rf`. No test may reach the
real data: a test that leaves `XDG_DATA_HOME` unset, empty or relative also sets `HOME`
to a fresh temporary folder and runs in another temporary folder.

## 1. Storage failures named

- [x] 1.1 Docs and configuration (Lead), before the test-engineer run: design D4's
  README lines and the quoted rule in `openspec/config.yaml`.
- [x] 1.2 Tests (test engineer), as design D1, D2 and D3 (the newer database) and its
  Test strategy say:
  - `failure_reporting.feature`: the scenarios of the failure-reporting delta's ADDED
    requirements, by name: "Damaged task database reported", "Database from a newer tq
    refused naming the file", "Quick check on a database from a newer tq names the file",
    "Folder in place of the task database reported", "Quick check on a folder in place of
    the task database reported", "Data location that cannot be opened reported", "Quick
    check on a data location that cannot be opened reported"; and the new GIVEN line of
    "Data location cannot be written" ("the user may still enter the data location and
    read the files in it");
  - unit: `_recognized` by result code for CORRUPT and for CANTOPEN on a folder; the
    three new messages and `newer_version_error`'s message, exactly; the real
    damaged-page test (`test_a_real_damaged_page_is_a_failed_file`) now expects
    `DatabaseDamagedError` (rename it to match); `database_location` and `database_path`
    refuse a data folder of mode `0o000` with `DataFolderNotOpenedError` and create
    nothing, and accept one of mode `0o500` (both skipped as root);
    `ensure_schema` refuses a newer database naming the file; `claim_due_tasks` on a
    newer database names the file;
  - end-to-end, in `tests/e2e/test_failures_e2e.py`: a damaged file, a newer file, a
    folder in place of the file (`add` and `watch --once`), a data folder of mode
    `0o000` (`list` and `watch --once`).
  - Tests: `tests/features/failure_reporting.feature`, `tests/support/steps_failures.py`,
    `tests/unit/storage/test_failures.py`, `tests/unit/storage/test_paths.py`,
    `tests/unit/storage/test_task_store_migration.py`,
    `tests/unit/storage/test_reminders.py`, `tests/e2e/test_failures_e2e.py`.
  - Reuse: `tests/support/world.py` (the `World`), `tests/support/steps_common.py`,
    `tests/support/steps_reminders.py` (the `tq watch --once` step),
    `tests/support/sqlite_errors.py`, `configured_settings` from
    `tests/support/configuration.py`, the fixtures of `tests/unit/storage/` and
    `tests/e2e/conftest.py` (`tq`, `tq_env`, `data_home`); the existing permission tests
    in `tests/unit/storage/test_failures.py` and `tests/e2e/test_failures_e2e.py` for
    skipping as root.
  - Design: D1, D2, D3, Test strategy.
  - Signatures: `DatabaseDamagedError(database: Path, detail: str)`,
    `DatabaseIsAFolderError(database: Path, program: str)`,
    `DataFolderNotOpenedError(folder: Path)` (all in `tq.storage.failures`, subclasses of
    `TqError`); `newer_version_error(database: Path, version: int, program: str) ->
    DatabaseVersionError`; `ensure_schema(connection: sqlite3.Connection, database: Path,
    program: str) -> None` (both in `tq.storage.schema`); unchanged:
    `reported_as_tq_errors(database: Path, settings: Settings)`,
    `database_location(environment: Environment, settings: Settings) -> Path`,
    `database_path(environment: Environment, settings: Settings) -> Path`,
    `claim_due_tasks(db_path: Path, now: datetime, settings: Settings) -> list[Task]`.
  - Red: the unit tests fail with `ImportError` on the new names, a `TypeError` on the
    new `database` parameter, or today's message (`could not be used`, `This task database
    was made`); the behavior and end-to-end tests fail on today's line (`could not be
    used`, no file named, `cannot write the output: Permission denied`). The new GIVEN
    line of "Data location cannot be written" and the `0o500` unit test pass by design
    (boundary guards).
  - Run: `uv run pytest tests/features/test_failure_reporting.py tests/unit/storage/test_failures.py tests/unit/storage/test_paths.py tests/unit/storage/test_task_store_migration.py tests/unit/storage/test_reminders.py tests/e2e/test_failures_e2e.py -q --tb=line -rf`.
- [x] 1.3 Code (software engineer): D1, D2, and D3's newer-database message with the
  `database` parameter. The lock-free read of D3 is group 2.
  - Code: `src/tq/storage/failures.py`, `src/tq/storage/paths.py`,
    `src/tq/storage/schema.py`, `src/tq/storage/task_store.py`,
    `src/tq/storage/reminders.py`, `src/tq/service/opening.py` (docstring only).
  - Makes 1.2 pass. Run: `uv run python scripts/run_gates.py`.

## 2. Reading without the write lock

- [x] 2.1 Tests (test engineer), as design D3 and its Test strategy say:
  - `task_list.feature`: "Listing while another program writes", "Listing the done view
    while another program writes";
  - unit: `ensure_schema` on a current database returns while another connection holds
    `BEGIN IMMEDIATE` (well under the busy timeout it was given), and still creates a new
    file and upgrades an older one;
  - end-to-end: `tq list` while another process holds the write lock exits 0 with the
    saved tasks, well under the 5 s busy timeout.
  - Tests: `tests/features/task_list.feature`, `tests/support/steps_list.py`,
    `tests/unit/storage/test_task_store_concurrency.py`,
    `tests/unit/storage/test_task_store_migration.py`, `tests/e2e/test_list_e2e.py`.
  - Reuse: `tests/support/world.py`, `tests/support/steps_common.py`, the lock steps in
    `tests/support/steps_failures.py` ("another program holds a write lock ...") and
    `tests/support/steps_reminders.py`; `test_a_lock_held_past_the_real_timeout` in
    `tests/e2e/test_failures_e2e.py` for holding a lock from another process.
  - Design: D3, Test strategy.
  - Signatures: `ensure_schema(connection: sqlite3.Connection, database: Path, program:
    str) -> None`; `TaskStore(db_path: Path, settings: Settings)`,
    `TaskStore.all_tasks(self) -> list[Task]` (unchanged).
  - Red: the command or `ensure_schema` waits out the busy timeout and fails with the busy
    line (`DatabaseBusyError` in unit tests); the create and upgrade tests pass by design
    (boundary guards).
  - Run: `uv run pytest tests/features/test_task_list.py tests/unit/storage/test_task_store_concurrency.py tests/unit/storage/test_task_store_migration.py tests/e2e/test_list_e2e.py -q --tb=line -rf`.
- [x] 2.2 Code (software engineer): D3's lock-free version read.
  - Code: `src/tq/storage/schema.py`.
  - Makes 2.1 pass. Run: `uv run python scripts/run_gates.py`.

## 3. The data location and the `/mnt` refusal specified

These tests pass on the current code by design (design: Tests that pass on the current
code). Each is accepted with `--passing` after a mutation the Lead runs.

- [x] 3.1 Tests (test engineer):
  - `task_capture.feature`: "Tasks kept in the folder XDG_DATA_HOME names", "Unset
    XDG_DATA_HOME uses the home folder", "Empty XDG_DATA_HOME ignored", "Relative
    XDG_DATA_HOME ignored", "Empty database file used as a new database";
  - `failure_reporting.feature`: the MODIFIED `/mnt` scenarios' wording ("prints on
    standard error one line starting `tq: `"): the steps check standard error, and
    standard output is empty; the new scenarios "Completing a task on a Windows mount
    refused" and "Quick check on a Windows mount refused";
  - end-to-end: a relative `XDG_DATA_HOME` with `HOME` and the working folder set to
    temporary folders stores the task under `<HOME>/.local/share/tq/tq.db`.
  - Tests: `tests/features/task_capture.feature`, `tests/support/steps_capture.py`,
    `tests/features/failure_reporting.feature`, `tests/support/steps_failures.py`,
    `tests/e2e/test_add_e2e.py`.
  - Reuse: `tests/support/world.py`, `tests/support/steps_common.py`, the `/mnt` steps
    already in `tests/support/steps_failures.py`, `tests/support/steps_reminders.py` (the
    `tq watch --once` step), `tests/e2e/conftest.py` (`tq`, `tq_env`).
  - Design: Tests that pass on the current code, Test strategy.
  - Signatures: none new; `Environment.data_home(self) -> Path` (unchanged).
  - Red: none; passing by design, each proven by a mutation (Lead).
  - Run: `uv run pytest tests/features/test_task_capture.py tests/features/test_failure_reporting.py tests/e2e/test_add_e2e.py -q --tb=line -rf`.
- [x] 3.2 Mutations (Lead), as design "Tests that pass on the current code" lists them.
  Each makes its test fail; then restore, and run `uv run python scripts/run_gates.py`.

## 4. Integration checks

- [x] 4.1 `code-reviewer` on the change's diff (the `verify` task), and the triaged
  findings.
- [x] 4.2 `/architect review settle-database-failures` if the `verify` task lists a
  `TRIGGER`, and its report.
- [x] 4.3 `ux-reviewer` (storage messages and README are user-visible text).
- [x] 4.4 `/qa settle-database-failures`, with QA-084, QA-085 and QA-086 rerun against the
  new expectations, and an exact report of its results; D-11 verified.
- [x] 4.5 The gate command passes; the acceptance report (G2).
- [ ] 4.6 At CLOSE (Lead): failure-reporting's Purpose names the `/mnt` refusal, the
  damaged and the newer database (design D4).

## 5. Fixes after the first review round (2026-11-30)

Findings: code review F-01 to F-05, UX review F-01 and F-02, prompt audit F-01, QA D-13.

- [x] 5.1 Docs (Lead): design D2 (a folder above the data folder) and D5 (D-13); README's
  `.recover` command line (UX F-02); the storage rule's sentence (prompt audit F-01);
  D-13 `fixing: settle-database-failures`.
- [x] 5.2 Tests (test engineer):
  - a data home of mode `0o000` above an existing data folder: `database_location` and
    `database_path` raise `DataFolderNotOpenedError` naming the data folder (unit, in
    `test_paths.py`); `tq list` and `tq watch --once` print the cannot-open line (e2e, in
    `test_failures_e2e.py`) (code F-01, UX F-01);
  - `reported_as_tq_errors` with a `SQLITE_CANTOPEN` error for a database in a folder of
    mode `0o000` gives a `TqError`, not a `PermissionError` (code F-01);
  - a data folder of mode `0o600` is refused (code F-02);
  - `steps_list.py`'s lock helper shares the one in `steps_failures.py`, with one
    shortened-timeout constant and no `None` branch (code F-05);
  - a newer database in rollback-journal mode, with another connection holding
    `BEGIN IMMEDIATE`, makes `TaskStore` raise `DatabaseVersionError` well under the busy
    timeout (D-13; unit, in `test_task_store_migration.py`); `enable_write_ahead_log` on a
    file in rollback-journal mode switches it (in `test_task_store_retry.py` or
    `test_task_store.py`).
  - Tests: `tests/unit/storage/test_paths.py`, `tests/unit/storage/test_failures.py`,
    `tests/e2e/test_failures_e2e.py`, `tests/support/steps_list.py`,
    `tests/support/steps_failures.py`, `tests/unit/storage/test_task_store_migration.py`,
    `tests/unit/storage/test_task_store_retry.py`, `tests/unit/storage/test_task_store.py`.
  - Design: D2, D5.
  - Signatures: `open_connection(db_path: Path, busy_timeout_seconds: float) ->
    sqlite3.Connection`; `enable_write_ahead_log(connection: sqlite3.Connection,
    busy_timeout_seconds: float) -> None` (in `tq.storage.connection`).
  - Run: `uv run pytest tests/unit/storage/test_paths.py tests/unit/storage/test_failures.py tests/e2e/test_failures_e2e.py tests/features/test_task_list.py tests/unit/storage/test_task_store_migration.py tests/unit/storage/test_task_store_retry.py tests/unit/storage/test_task_store.py -q --tb=line -rf`.
- [x] 5.3 Code (software engineer): D2's `os.stat` check, `_recognized`'s and
  `_may_write`'s `os.path` calls, `DatabaseFailedError`'s docstring (code F-03),
  `claim_due_tasks`'s docstring (code F-04), D5.
  - Code: `src/tq/storage/paths.py`, `src/tq/storage/failures.py`,
    `src/tq/storage/reminders.py`, `src/tq/storage/connection.py`,
    `src/tq/storage/task_store.py`.
  - Run: `uv run python scripts/run_gates.py`.

## 6. Fixes after the second review round (2026-11-30)

Findings: code review rerun F-01 to F-03, UX review rerun F-01 and F-02. Minor only: fixed
with no third review; the test fix is proven by a mutation (Lead).

- [x] 6.1 Docs (Lead): the storage rule, the README tree line and ADR-02 name
  `enable_write_ahead_log` (code F-01); design D3's note; README's `-wal` and `-shm` files
  and the folders above the data folder (UX F-01, F-02); design D2's `_recognized` line.
- [x] 6.2 Tests (test engineer): `test_cannot_open_in_a_closed_folder_is_a_tq_error_not_a_permission_error`
  asserts `DataFolderNotOpenedError` naming the closed folder (code F-03).
  - Tests: `tests/unit/storage/test_failures.py`.
  - Run: `uv run pytest tests/unit/storage/test_failures.py -q --tb=line -rf`.
- [x] 6.3 Code (software engineer): `_recognized`'s closed-folder line (design D2, end);
  `paths.py`'s two `Raises:` lines and the `except OSError` comment (code F-02).
  - Code: `src/tq/storage/failures.py`, `src/tq/storage/paths.py`.
  - Run: `uv run python scripts/run_gates.py`.
