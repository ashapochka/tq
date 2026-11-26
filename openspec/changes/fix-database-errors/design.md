# Design

## Context

See proposal.md. Facts that shape the design, checked on 2026-11-26:

- `cli.main` catches `TqError`, `KeyboardInterrupt` and `SystemExit` only. `run()`
  calls `sys.exit(main(...))` and is the `tq` entry point (`tq = "tq.cli:run"`).
- `cli/__init__.py` is at 197 of 200 lines, `service.py` at 183 and
  `storage/task_store.py` at 171 (the size test covers `src/tq` and `scripts/`).
- `paths.data_directory` calls `directory.mkdir(parents=True, exist_ok=True)`, which
  raises `PermissionError` when the parent may not be written (D-02, QA-044).
- `connection.open_connection`, `TaskStore.__init__`, `add` and `all_tasks` document
  `sqlite3.OperationalError` or `sqlite3.IntegrityError` in `Raises:`.
- The failures surface as:
  - `sqlite3.OperationalError("attempt to write a readonly database")` for a read-only
    directory;
  - `sqlite3.DatabaseError("file is not a database")` for a corrupt file;
  - `sqlite3.OperationalError("database is locked")` after the 5-second busy timeout;
  - `OverflowError("Python int too large to convert to SQLite INTEGER")` for an ID of
    2**63 or more (D-01);
  - `sqlite3.OperationalError("too many SQL variables")` for about 32 000 IDs (D-07).
- SQLite here is 3.53.1, with a variable limit of 32 766. SQLite before 3.32 allowed only
  999, and the minimum Python, 3.10, may ship such a version.
- D-08: the output of `print` sits in Python's buffer and the flush at interpreter exit
  fails. The traceback-like message is printed by the interpreter, and the status is 120.
- The tests run as user 1000 (not root), so permission tests are meaningful here; root
  ignores file permissions.
- ADR-16 (proposed, drafted for this change) decides the error rules this design applies:
  rules 3 and 4.

## Goals / Non-Goals

**Goals:**
- Each failure in the proposal ends in one `tq:` line and exit status 1, or, for the
  closed pipe, silently with 141.
- The stored tasks and the database file are unchanged by any failure.
- Storage's contracts name only `TqError` subclasses, and a test keeps them that way.
- The remaining design rules (B-22) are tests.

**Non-Goals:**
- Moving the existing command hints out of `domain` and `service` (ADR-16 rules 1 and 2):
  that belongs to the B-21 change.
- A catch-all handler. It would turn real bugs into vague messages.
- Fixing D-04 to D-06.
- Changing the busy timeout.

## Decisions

**Storage translates at its public boundary (ADR-16 rule 3).**
- A new module, `storage/failures.py`, holds the storage error classes and one context
  manager, `reported_as_tq_errors(database: Path)`. Inside its `with` block it turns:
  - text containing `"readonly"`, or a `PermissionError`, into
    `DataNotWritableError(folder)`;
  - `sqlite3.DatabaseError` with `"not a database"` into `NotADatabaseError(file)`;
  - `sqlite3.OperationalError` with `"locked"` or `"busy"` into `DatabaseBusyError(file)`;
  - `sqlite3.OperationalError` naming a read or write failure ("disk I/O error", "unable to
    open", "disk is full", "malformed") into `DatabaseFailedError(file, detail)`, carrying
    SQLite's own text. Any other `sqlite3` error, `IntegrityError` included, is a bug in
    `tq` and is left alone (corrected during review: the first version translated every
    `sqlite3.Error`, which contradicted ADR-16 rule 3).

  Each raises `... from error`. Other `OSError`s and non-database exceptions pass through
  untouched, by ADR-16's "match only what it can name".
- `TaskStore.__init__` and each public `TaskStore` method run their body inside it, as one
  `with reported_as_tq_errors(self._database):` block. (A decorator was planned; it needed a
  `Protocol` for the store's path, which the rules allow only with two uses, so the plain
  block was used instead, during apply.)
- `paths.data_directory` wraps its `mkdir`: a `PermissionError` becomes
  `DataFolderNotCreatedError(directory, "you may not write to the folder that would contain
  it")`; any other `OSError` (a file in the way, a full disk) gives the system's own reason,
  so no cause is claimed that was not checked (code review).
- "unable to open" from SQLite means a permission problem when this user may not write the
  file or its folder (checked with `os.access`), and is then `DataNotWritableError`;
  otherwise it is `DatabaseFailedError`, whose message ends "Check the file and the disk
  it is on, then try again." (code review).
- `DataDirectoryError` (the `/mnt` refusal) and `DatabaseVersionError` stay where they
  are. Moving them would only be churn.
- Rejected:
  - one `try` in `service`: the service may not import `sqlite3`, so it cannot catch it;
  - a handler in `cli`: forbidden by ADR-04;
  - translating in `connection.open_connection` only: the lock and read-only errors also
    occur later, inside a transaction.

**Messages** (complete sentences with no command or option, ADR-16 rule 1; the specs fix
only their gist):
- `Cannot write the task data in <folder>: check that you may write to that folder and the files in it.` (This also covers a read-only database file in a writable folder.)
- `Cannot create the data folder <folder>: you may not write to its parent folder. Create
  it yourself or set XDG_DATA_HOME to a folder you own.`
- `<file> is not a tq task database. It has not been changed; move it aside to start a new
  one.`
- `The task database <file> is busy: another program has been writing to it for more than
  5 seconds. Try again.`
- `The task database <file> could not be used: <SQLite's text>.`

**IDs that cannot exist (D-01).**
- `rows.load_tasks` drops IDs above `MAX_STORABLE_ID = 2**63 - 1` before querying. The
  existing logic then reports them as missing (`UnknownTaskError`), the same path as any
  unknown ID.
- The constant lives in `storage/rows.py`, because it is SQLite's limit, not a domain
  rule.
- Rejected: a domain check at parse time. It would refuse `#99…` with a different message
  than an unknown ID, which the spec rules out.

**At most 1000 IDs (D-07).** Repeated IDs count toward the limit, as given; the limit is
checked in the service, after the command line has opened the database. Checking it
earlier in `cli` was weighed after the code review and left out: the spec's "before
reading or changing any task" holds, and `cli/__init__.py` has no free lines (B-23).

- `domain/task_ids.py` gains `MAX_IDS_PER_COMMAND = 1000` and `check_id_count(ids)`, which
  raises `TooManyTaskIdsError` (in `domain/errors.py`: it is about input) with `At most
  1000 task IDs can be given at once; <n> were given.`
- `TaskService.complete_tasks`, `remove_tasks` and `restore_tasks` call it first.
- `rows.load_tasks` also queries in chunks of 500, so 1000 IDs stay below the 999-variable
  limit of older SQLite.
- Rejected: no limit, only chunking. 40 000 unknown IDs would print 40 000 sentences.

**Closed pipe (D-08).**
- New module `cli/exits.py` with `finish(command, stdout) -> int` (output that cannot be
  written for another reason, such as a full disk, is one `tq:` line and status 1): it runs the command,
  flushes standard output
  and, on `BrokenPipeError`, points file descriptor 1 at `/dev/null` (`os.dup2`), so the
  interpreter's final flush stays silent, and returns `EXIT_CLOSED_PIPE = 141`
  (128 + SIGPIPE, what shells report for tools stopped by a closed pipe).
- `run()` becomes `sys.exit(exits.finish(lambda: main(...), sys.stdout))`, so a
  `BrokenPipeError` raised while printing is caught too.
- It lives in its own module because `cli/__init__.py` has 3 lines left, and the job,
  ending the process cleanly, is separate.
- `EXIT_CLOSED_PIPE` joins the exit codes in the module docstring.

**Fitness tests (B-22, plus ADR-16 test (c))**, in `tests/unit/test_architecture.py`, or a
new `test_architecture_rules.py` if the first would pass 200 lines. All are AST or text
checks:
- no `Raises:` under `tq.storage` names `sqlite3.` or `OSError`;
- `tq.service` imports neither `sqlite3` nor `os`;
- no `print`, `input` or `sys.exit` call, and no `sys.stdin` use, outside `tq.cli`;
- `datetime.now`, `time.time` and `date.today` are called only in `tq.cli`;
- `len(_MIGRATIONS) == SCHEMA_VERSION - 1`, and every migration statement starts with
  `CREATE` or `ALTER TABLE ... ADD`;
- every dataclass under `tq.domain` is `frozen=True`;
- no class under `tq` derives from `ABC` or `Protocol`.

Each checker is tested on a small sample that breaks it, as in `test_arch_docs.py`.
ADR-16's tests (a) and (b), about `COMMAND_NAME` and options in raised strings, go to the
B-21 change.

**Package tree** (new modules marked +):

```
src/tq/
  cli/__init__.py        cli      run(): now ends through exits.finish
  cli/exits.py         + cli      flush stdout; closed pipe -> silent 141
  service.py             service  calls check_id_count in done/rm/restore
  domain/errors.py       domain   + TooManyTaskIdsError
  domain/task_ids.py     domain   + MAX_IDS_PER_COMMAND, check_id_count
  storage/failures.py  + storage  storage TqError subclasses; reported_as_tq_errors
  storage/paths.py       storage  mkdir failure -> DataFolderNotCreatedError
  storage/rows.py        storage  MAX_STORABLE_ID filter; chunked IN queries
  storage/task_store.py  storage  each public method runs inside reported_as_tq_errors
  storage/connection.py  storage  contract docstring only
```

Dependency rules are unchanged (ADR-04): `cli` imports no `tq.storage`, so it reports
storage errors through `TqError`. Abstractions: `reported_as_tq_errors` is a context manager with seven uses (`__init__`, the
five store methods, and `paths`). No class hierarchy beyond `TqError` subclasses.

**Docstring contracts:**
- `TaskStore.__init__` and each method: `Raises: DataNotWritableError, NotADatabaseError,
  DatabaseBusyError, DatabaseFailedError`, each with its condition. Nothing is changed
  when any is raised.
- `data_directory`: `Raises: DataDirectoryError (/mnt), DataFolderNotCreatedError`.
- `check_id_count(ids)`: `Raises: TooManyTaskIdsError` if there are more than 1000.
- `finish(command, stdout)`: returns the command's status, or 141 when standard output's
  reader went away.

**Test strategy:**
- **Behavior** (in-process through `cli.main`, one Gherkin scenario per spec scenario):
  `tests/features/failure_reporting.feature` for the storage and pipe scenarios; the
  long-ID and 1000-ID scenarios go in the existing `task_completion.feature` and
  `task_removal.feature`, next to the requirements they extend.
  - the read-only and not-creatable folders use `chmod` on a temporary folder;
  - "busy" holds a lock with a second `sqlite3` connection in the test and shortens
    `BUSY_TIMEOUT_SECONDS` to 0.2 s with `monkeypatch`. The scenario's "five seconds" is
    the configured timeout, and the real 5 s is covered end to end;
  - the 1000 tasks are seeded in one transaction by a support helper, not 1000 `add`s;
  - the closed pipe runs `finish` on a real `os.pipe()` whose read end is closed; for
    `done`, the store is checked afterwards (the change was committed before printing).
- **End-to-end** (`tests/e2e/test_failures_e2e.py`, the installed `tq` as a subprocess):
  - a read-only folder;
  - a corrupt file, checking byte-for-byte that it is unchanged;
  - a lock held by a helper process for 6 s, with the real 5-second timeout (one slow
    test, about 5 s);
  - `tq list | head -1` with 200 tasks: stderr empty, exit 141;
  - and in all of them, no `Traceback` in stderr.
- **Unit:**
  - `failures.py` on each translated condition and on errors it leaves alone;
  - `paths` with a failing `mkdir`;
  - `rows` with an ID of 2**63 and 1000 IDs;
  - `task_ids.check_id_count` at 1000 and 1001;
  - `exits.finish`.
- Permission tests skip only when run as root, with that reason, because root bypasses
  them.
- Gates: ruff (`--no-cache`, the project's rule set), mypy strict on `src/`, pytest with
  the 90% branch-coverage floor (the measured baseline is 100%), the traceability check
  and `openspec validate --all --strict`.

## Risks / Trade-offs

- [Matching SQLite's message text breaks if SQLite rewords it.] Mitigation: a mismatch
  falls to `DatabaseFailedError`, still one line, and each pattern has a unit test against
  a real SQLite.
- [A new `TaskStore` method could forget its `with` block.] Mitigation: a fitness test checks
  that every public method runs inside `reported_as_tq_errors` (added after the architect review).
- [The 5-second end-to-end test slows the suite.] It is one test; the behavior layer uses
  0.2 s.
- [Exit status 141 is unusual for a Python tool.] It is what `git log | head` reports and
  what `set -o pipefail` scripts expect. The spec states it, so it is tested.
- [B-19 waits.] It is re-triggered "with B-21", the next change that touches add or due.

## Migration Plan

No data or schema change. Rollback is reverting the commit.
