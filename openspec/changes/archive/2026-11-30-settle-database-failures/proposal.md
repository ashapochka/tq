# Proposal

## Why

The failure-reporting spec promises that a task database `tq` cannot use is reported in
one line that names the file and says what the user can do. Five cases break that promise
today, and none has a scenario (B-68, D-11):

- A damaged file (`database disk image is malformed`) is told to "try again", but trying
  again will not mend it.
- A database made by a newer `tq` is refused by a line that names no file.
- A folder where the database file should be gets SQLite's "unable to open database
  file".
- A data folder the user may not open makes every command say
  `tq: cannot write the output: Permission denied`.
- No spec says what an empty database file is.

Also, `tq list` waits five seconds and then fails while another program writes, though a
reader need not wait in write-ahead-log mode (B-71). The cause is that every command opens
the database inside a write transaction to check the schema version.

Finally, the data location is used by several specs but never defined. The `/mnt` refusal
does not name its stream, and only `add` and `list` have a scenario for it (B-85).

## What Changes

- **A damaged database** is reported as damaged, with what can still be done:
  `tq: The task database <file> is damaged: database disk image is malformed. It has not
  been changed. SQLite's .recover command may save its tasks; otherwise restore it from a
  backup or move it aside to start a new one.`
- **A database from a newer `tq`** is refused with the same line as today, now naming the
  file (fixes D-11): `tq: The task database <file> was made by a newer version of tq
  (schema 1000; this version understands up to 3). Upgrade this program instead of using
  the file.` `tq watch --once` uses the same line.
- **A folder in place of the database file**:
  `tq: <file> is a folder, not a tq task database. It has not been changed; move it aside
  to start a new one.`
- **A data folder the user may not open**, for every command including `tq watch`:
  `tq: Cannot open the data folder <folder>: permission denied. Check that you may open
  that folder and read and write the files in it.`
- **An empty database file** is used as a new database, as it is today. Now a spec says
  so.
- **Reading never waits for a writer**: `tq list`, in every view, shows the tasks as they
  were saved, at once, while another program is writing. Only a first use that must create
  or upgrade the database still waits for the write lock.
- **The data location is defined once**: the folder `tq` in `XDG_DATA_HOME` when that is
  an absolute path, otherwise `~/.local/share/tq`. There is a scenario for each case
  (absolute, unset, empty, relative), and a relative or empty value is ignored.
- **The `/mnt` refusal** says its line goes to standard error and gets a scenario for a
  changing command (`tq done`) and for `tq watch --once`. Failure-reporting's Purpose names it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `failure-reporting`: new requirements and scenarios for a damaged database, a newer
  database, a folder in place of the file and a data folder that cannot be entered (each
  for `watch --once` too, except the damaged file). "Data location cannot be written"
  says the user may still enter the folder, so the two permission cases do not overlap.
  The `/mnt` requirement names standard error and gains a `done` and a `watch --once`
  scenario. The Purpose names the `/mnt` refusal; the Lead edits it at CLOSE, since a
  delta cannot carry a Purpose.
- `task-list`: a new requirement says `tq list`, in every view, does not wait for a
  writer.
- `task-capture`: a new requirement defines the data location and the database file,
  with a scenario each for an absolute, unset, empty and relative `XDG_DATA_HOME`, and an
  empty file counted as a new database.

## Impact

- Backlog: completes B-68, B-71 and B-85; fixes D-11.
- Decisions: no new ADR. This agrees with ADR-02 (WAL; a reader no longer takes the write
  lock), ADR-06 (a newer database is still refused and never modified; the upgrade still
  runs in one transaction that re-reads the version), ADR-10 (the data directory as
  defined there) and ADR-16 (storage turns the `PermissionError` into a `TqError`, rule 3;
  the new messages are true for every command, rule 1).
- Code: `src/tq/storage/` only: `failures.py` (two new errors, damage told apart from other
  failures), `schema.py` (the version read before any lock; the file named in the
  refusal), `paths.py` (the folder that cannot be opened), `task_store.py` and
  `reminders.py` (pass the file to the schema check).
- Tests: `failure_reporting.feature`, `task_list.feature` and `task_capture.feature` with their steps; unit
  tests in `tests/unit/storage/`; end-to-end tests in `tests/e2e/test_failures_e2e.py`,
  `test_list_e2e.py` and `test_add_e2e.py`. Spec review:
  `docs/reviews/spec-review/2026-11-30-settle-database-failures.md` (7 findings, all fixed
  in the delta).
- Docs: `README.md` (the data paragraph: damaged, newer, empty file, reading during a
  write); `openspec/config.yaml` (one rule under `tasks` was read as a mapping because of
  an unquoted `: `, so OpenSpec ignored every task rule: quote it); the QA scenarios
  QA-084, QA-085 and QA-086 get the new expectations from QA.
- Data: no schema change.

## Assumptions

- "A reading command" is `tq list` in each of its views. `tq when` opens no database, and
  every other command changes tasks and waits for the write lock as before.
- A data folder that cannot be opened, itself or because a folder above it cannot be
  searched, is checked before the database is opened, so it is reported the same way
  whatever SQLite would have said.
- The README gives the full `.recover` command line; the error line names only the
  command, to stay readable.
- The damaged-file advice names SQLite's `.recover` command but not its full command line.
  The line stays readable, and the command differs by SQLite version (the user's choice:
  name the recovery).
- An input/output failure and a full disk keep today's "Check the file and the disk it is
  on, then try again".
