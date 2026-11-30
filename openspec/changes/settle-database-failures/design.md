# Design: settle-database-failures

Backlog: B-68, B-71, B-85; defect D-11.

## Interview

2026-11-30, at PROPOSE:

- **Does a reader wait for another program's write lock (B-71)?** The user chose:
  readers never wait. `tq list`, in every view, shows the saved tasks at once while
  another program writes. Only a first use that must create or upgrade the database still
  waits.
- **The damaged-database advice (B-68)?** The user chose to name SQLite's recovery, as
  well as restoring from a backup and moving the file aside.

## What happens today (measured on the installed `tq`, 2026-11-30)

| Case | Today |
|---|---|
| Damaged pages (`SQLITE_CORRUPT`) | `tq: The task database <file> could not be used: database disk image is malformed. Check the file and the disk it is on, then try again.` |
| Folder in place of `tq.db` | `tq: The task database <file> could not be used: unable to open database file. Check the file and the disk it is on, then try again.` |
| Zero-byte `tq.db` | used as a new database (`No tasks.`, the file becomes a database) |
| Newer schema | `tq: This task database was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.` (D-11: no file) |
| `chmod 000` on the data folder | `tq: cannot write the output: Permission denied`, exit 1, also for `watch --once` |
| `tq list` while another program holds a write lock | waits 5 s, then the busy line, exit 1; `watch --once` returns at once |

The cause of the last row: `ensure_schema` reads the schema version inside
`transaction` (`BEGIN IMMEDIATE`), so every open takes the write lock. The cause of the
`chmod 000` row: SQLite fails with `SQLITE_CANTOPEN`, then `failures._may_write` calls
`Path.exists` on a file in a folder that cannot be searched. That raises a
`PermissionError` that leaves storage, and `cli/exits.py` reports it as an output failure.

## D1. Three new storage errors (`src/tq/storage/failures.py`)

Each is a `TqError` subclass, and the `tq: ` prefix comes from `cli` as for every
`TqError`. The messages are true for every command (ADR-16 rule 1).

```python
class DatabaseDamagedError(TqError):
    """The database file is an SQLite database whose content is damaged."""

    def __init__(self, database: Path, detail: str) -> None: ...


class DatabaseIsAFolderError(TqError):
    """A folder stands where the database file should be."""

    def __init__(self, database: Path, program: str) -> None: ...


class DataFolderNotOpenedError(TqError):
    """The data folder exists, but this user may not open (search) it."""

    def __init__(self, folder: Path) -> None: ...
```

Messages, exactly (`{detail}` is SQLite's own text, `str(error)`):

- `DatabaseDamagedError`: `The task database {database} is damaged: {detail}. It has not
  been changed. SQLite's .recover command may save its tasks; otherwise restore it from a
  backup or move it aside to start a new one.`
- `DatabaseIsAFolderError`: `{database} is a folder, not a {program} task database. It has
  not been changed; move it aside to start a new one.`
- `DataFolderNotOpenedError`: `Cannot open the data folder {folder}: permission denied.
  Check that you may open that folder and read and write the files in it.`

`_FAILED_FILE` loses `SQLITE_CORRUPT`; `DatabaseFailedError` keeps its wording for an
input/output failure, a full disk and any other `SQLITE_CANTOPEN`. `_recognized` checks,
in this order:

1. `SQLITE_CANTOPEN` and `database.is_dir()`: `DatabaseIsAFolderError(database,
   settings.command)`;
2. `SQLITE_READONLY`, or `SQLITE_CANTOPEN` and not `_may_write(database)`:
   `DataNotWritableError` (as today);
3. `SQLITE_NOTADB`: `NotADatabaseError` (as today);
4. `SQLITE_CORRUPT`: `DatabaseDamagedError(database, str(error))`;
5. locked: `DatabaseBusyError` (as today);
6. `_FAILED_FILE`: `DatabaseFailedError` (as today).

The docstring of `reported_as_tq_errors` lists the two new raises.

## D2. The data folder that cannot be opened (`src/tq/storage/paths.py`)

`_checked_directory` is shared by `database_location` (`watch`) and `database_path`
(every other command). After its `/mnt` check, it refuses a data folder that exists but
cannot be searched:

```python
if os.path.isdir(directory) and not os.access(directory, os.X_OK):
    raise DataFolderNotOpenedError(directory)
```

`os.path.isdir` never raises; a folder that does not exist yet goes on as today (created by
`data_directory`, left alone by `database_location`). Because the check comes before any
file in the folder is touched, the `PermissionError` of today cannot arise there. The
docstrings of `database_location`, `data_directory`, `database_path`,
`service/opening.py`'s `open_task_service` and `storage/reminders.py`'s `claim_due_tasks`
name `DataFolderNotOpenedError`.

A folder *above* the data folder that cannot be searched also means the user may not enter
the data folder (the requirement's "whatever their other permissions"). `os.path.isdir`
hides that EACCES and returns False, so the check above would let it through: `watch
--once` would then leak a `PermissionError` from `db_path.exists()` (Python 3.11 to 3.13)
as "cannot write the output", and the other commands would say the folder cannot be
created. So the check stats the folder itself, after the review (code review F-01, UX
review F-01):

```python
try:
    is_folder = stat.S_ISDIR(os.stat(directory).st_mode)
except PermissionError:  # a folder above it cannot be searched
    raise DataFolderNotOpenedError(directory) from None
except OSError:  # missing, or a file in the way: left to the create step
    is_folder = False
if is_folder and not os.access(directory, os.X_OK):
    raise DataFolderNotOpenedError(directory)
```

`_recognized` uses `os.path.isdir(database)`, and `_may_write` uses
`os.path.exists(database)`, so the storage boundary never lets an `OSError` out of its own
checks (ADR-16 rule 3).

After the second review round (code review F-03): `_recognized` names a folder that
became closed between the path check and the open, too. Before the not-writable branch:
`if code == sqlite3.SQLITE_CANTOPEN and not os.access(database.parent, os.X_OK): return
DataFolderNotOpenedError(database.parent)`, so the cannot-open line takes the place of the
cannot-be-written line there as well, as the requirement says.

## D3. Reading without the write lock; the newer database names its file (`schema.py`)

```python
def newer_version_error(database: Path, version: int, program: str) -> DatabaseVersionError: ...
def ensure_schema(connection: sqlite3.Connection, database: Path, program: str) -> None: ...
```

`newer_version_error` message, exactly: `The task database {database} was made by a newer
version of {program} (schema {version}; this version understands up to
{SCHEMA_VERSION}). Upgrade this program instead of using the file.`

`ensure_schema` reads the version before taking any lock, and takes the write lock only
when there is something to create or upgrade:

```python
def _checked_version(connection, database, program) -> int:
    """Read the schema version, refusing a newer one."""
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if version > SCHEMA_VERSION:
        raise newer_version_error(database, version, program)
    return version


def ensure_schema(connection, database, program):
    if _checked_version(connection, database, program) == SCHEMA_VERSION:
        return  # nothing to do: no write lock, so a reader never waits (B-71)
    with transaction(connection):
        # Read again under the lock: another program may have upgraded it meanwhile.
        version = _checked_version(connection, database, program)
        if version == 0:
            connection.execute(_CREATE_TASKS_TABLE)
        else:
            for step in _MIGRATIONS[version - 1 :]:
                for statement in step:
                    connection.execute(statement)
        connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
```

Setting `user_version` unconditionally under the lock avoids a branch that only a race can
reach (100% branch coverage, ADR-18): when another program upgraded first, the loop is
empty and the version is written again, unchanged. In write-ahead-log mode the first read
needs no lock, and neither does `enable_write_ahead_log`'s `PRAGMA journal_mode` (corrected during apply, D5) on a file already
in WAL mode. So `TaskStore.all_tasks` runs while another program writes, and sees the
last saved state. A command that changes tasks still waits in its own `transaction`.

Callers: `TaskStore.__init__` passes `db_path`; `storage/reminders.py`'s `_claim` gains a
`database: Path` parameter (private) and passes it to `newer_version_error`. The order
of `_claim`'s checks is unchanged.

## D5. The version is checked before the write-ahead-log switch (D-13, after QA)

QA found that a newer database in the rollback-journal mode, under another program's write
lock, makes `list` and `add` wait 5 s and print the busy line, not the newer line (D-13,
QA-149). Measured on 2026-11-30: a newer database already in write-ahead-log mode is
refused at once. The cause is that `open_connection` switches the file to write-ahead-log
mode before `ensure_schema` reads the version, and that switch needs the lock. The fix
moves the switch after the version check:

```python
def open_connection(db_path: Path, busy_timeout_seconds: float) -> sqlite3.Connection: ...
def enable_write_ahead_log(connection: sqlite3.Connection, busy_timeout_seconds: float) -> None: ...
```

- `open_connection` connects and sets `synchronous = FULL`; it no longer switches the mode.
  Its docstring says the caller switches the mode with `enable_write_ahead_log` after the
  schema check.
- `enable_write_ahead_log` is today's `_enable_write_ahead_log`, made public, unchanged
  (it returns at once when the file is already in that mode, so a reader takes no lock).
- `TaskStore.__init__`: `open_connection`, then `ensure_schema`, then
  `enable_write_ahead_log`, all inside the existing `try` that closes the connection on any
  error.

A new file is then created in the rollback-journal mode and switched right after, in the
same open; the switch's retry already handles two programs creating the file at once.
Every committed task is still in write-ahead-log mode with full synchronization (the
existing test `test_every_commit_is_synchronized_to_disk_in_write_ahead_log_mode`).

## D4. Docs and configuration (Lead)

- `README.md`, the **Data** paragraph: a sentence each for the new cases. The data
  location is defined once (an absolute `XDG_DATA_HOME`, otherwise `~/.local/share/tq`; a
  relative value is ignored). An empty `tq.db` is a new database. `tq list` shows the
  saved tasks while another program writes. A database from a newer `tq` is refused, the
  line naming the file. A damaged database is reported with SQLite's `.recover`, a
  backup, or moving it aside. The package tree's `failures.py` and `paths.py` lines if
  their summaries change.
- `openspec/config.yaml`: quote the `tasks` rule that starts `Group tasks as the
  change-lifecycle skill's PROPOSE step 3 says:`. Its unquoted `: ` makes YAML read it as a
  mapping, and OpenSpec then ignores every `tasks` rule ("Rules for 'tasks' must be an
  array of strings").
- At CLOSE, after the archive: failure-reporting's Purpose names the `/mnt` refusal (B-85
  F-05) and the damaged and newer database. A delta spec cannot carry a Purpose.

## Package tree and layers

No new module. Changed: `storage/failures.py`, `storage/paths.py`, `storage/schema.py`,
`storage/task_store.py`, `storage/reminders.py` (all persistence layer), and docstrings in
`service/opening.py` (application layer). The dependency rules of ADR-04 are unchanged:
`paths.py` already imports from `failures.py`. The new errors are three classes for three
conditions with three messages. They add no abstraction.

## Test strategy

Tooling as the project sets it: ruff (lint and format, `--no-cache`), mypy strict, pytest
with 100% branch coverage of `src/tq` and `scripts/` (ADR-18), the traceability check.

- **Unit** (`tests/unit/storage/`): `_recognized` by code (CORRUPT gives
  `DatabaseDamagedError`; CANTOPEN on a folder gives `DatabaseIsAFolderError`); each
  message's exact text; the real damaged-page test now expects `DatabaseDamagedError`.
  `_checked_directory`, through `database_location` and `database_path`, refuses a folder
  with mode `0o000` (skipped as root, as the existing permission tests are), and still
  accepts a folder of mode `0o500` (enter but not write) so that the cannot-be-written
  case stays as it is. For `ensure_schema`: on a current database it returns at once
  while another connection holds `BEGIN IMMEDIATE`, with a busy timeout above 1 s; it
  still creates a new file and upgrades an older one; a newer one is refused naming the
  file. `claim_due_tasks` on a newer database names the file.
- **Behavior** (`tests/features/`): every scenario of the three deltas, by name,
  in-process. A lock held "longer than five seconds" is a second connection holding
  `BEGIN IMMEDIATE` (and, for "Listing while another program writes", an uncommitted
  `INSERT` of "second") until after the WHEN step. On today's code the command then waits
  out the configured busy timeout and fails, so red is the busy line. "Damaged task
  database reported" stores 200 tasks and overwrites a page after the first one (as the
  existing unit test `test_a_real_damaged_page_is_a_failed_file` does), never the file's
  first 100 bytes. The unset, empty and relative `XDG_DATA_HOME` scenarios set `HOME` to
  a fresh temporary folder and change the current folder to another one: they must never
  reach the real home.
- **End-to-end**: in `tests/e2e/test_failures_e2e.py`, the installed command on a damaged
  file, a newer file (the line names the file), a folder in place of the file (`add` and
  `watch --once`), and a data folder of mode `0o000` (`list` and `watch --once`); in
  `tests/e2e/test_list_e2e.py`, `tq list` while another process holds the write lock
  (exit 0 well under the 5 s busy timeout); in `tests/e2e/test_add_e2e.py`, a relative
  `XDG_DATA_HOME` with `HOME` and the working folder set to temporary folders.

## Tests that pass on the current code

The task-capture scenarios (absolute, unset, empty and relative `XDG_DATA_HOME`, the
empty file) and the `/mnt` scenarios (the stream, `tq done`, `tq watch --once`) state
behavior the code already has (`watch --once` under `/mnt` was checked on 2026-11-30:
the refusal line, exit 1). They close coverage gaps (B-85). Each is accepted with
`--passing` once a mutation of the line it covers makes it fail (`mutation-spot-check`):
`Environment.data_home`'s absolute-path test and its empty-value test, the `/mnt` check
in `_checked_directory`. The empty-file scenario's mutation: `TaskStore.__init__` refusing
a zero-byte file. "Data location cannot be written" gains a GIVEN line (the user may still
enter the folder); its step sets mode `0o500` as before.

## ADR candidates

None. The read-without-lock rule follows from ADR-02 (WAL) and keeps ADR-06's guarantee:
an upgrade still runs in one transaction that re-reads the version.

## Estimate

Size: medium. Drivers: 3 capabilities modified (6 new requirements, 2 modified, 16 new
scenarios, 9 of them for new behavior); 5 source files changed, none new; 3 maker task
groups (two red/green, one tests-only with mutations) and the Lead's docs; no ADR.
Comparable changes in the estimates record: use-sqlite-error-codes (small, $7.12, 14 min:
the same module, one group), fix-red-ids-and-qa-commands (medium, $14.40, 35 min),
review-test-suite (medium, $22.03, 35 min). The reviews add QA, UX and the code review
(storage text is user-visible). The plan row was $18-36, 30-70 min.

Estimate: $20-38, 40-80 minutes from G1 to G2.

## Risks

- This change, low/low: a reader that opens a database whose write-ahead log needs
  recovery after a crash takes a lock briefly and could still report the busy line. It is
  rare (a crash during a write), and the line is still true. No register entry.
- This change, low/medium: the lock-free version read could race an upgrade by another
  program. Mitigated by D3: the version is read again under the lock before anything is
  written, so a reader that saw an old version upgrades nothing twice. A reader that saw
  the current version never writes. No register entry.
