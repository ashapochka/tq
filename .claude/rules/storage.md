---
paths:
  - "src/tq/storage/**"
---

# Storage rules

- SQLite in WAL mode (ADR-02), `synchronous=FULL`, busy timeout from `Settings`
  (`tuning.busy_timeout_seconds` in `src/tq/config.toml`, ADR-22); the reminder claim is the one
  exception, below. Every change is one
  explicit `BEGIN IMMEDIATE` transaction through `connection.transaction`; a crash
  leaves all of it or none of it. A read that must see one state across several
  statements, and changes nothing, uses `connection.read_transaction` (a deferred `BEGIN`:
  it does not wait for a writer in WAL mode); a change that follows such a read checks
  again inside its own `transaction` (polish-task-id-form, ADR-02;
  `test_no_write_sql_inside_a_read_transaction_of_storage` in
  `tests/shared/unit/test_architecture_rules.py` finds write SQL written inside the block; SQL in
  a function the block calls is left to review).
- Switching to WAL can be refused at once as locked (`failures.is_locked`; SQLite says
  "database is locked") without waiting for the busy timeout;
  `connection.enable_write_ahead_log` retries; `TaskStore.__init__` calls it after
  `ensure_schema`, so a newer database is refused without a lock (settle-database-failures,
  design D5). Keep that retry.
- Recognize an SQLite failure by its primary result code, through `failures.primary_code`
  or `failures.is_locked`: not by `sqlite_errorcode` directly (extended codes would not
  match) and never by its message text, which can change between versions. An error
  without a code is left alone (ADR-16 rule 3).
- `AUTOINCREMENT` on task IDs, so IDs are never reused, not even after a purge (ADR-24 rule
  1). `rm` only sets `removed_utc`. Only `erasure.py` deletes rows, and only tasks in the
  bin, after `check_all_in_bin` inside the transaction (ADR-24 rules 3 and 5; fitness test
  in `tests/shared/unit/test_architecture_rules.py`).
- Schema version (ADR-06) is `PRAGMA user_version`, set from `SCHEMA_VERSION`. Migrations are the
  numbered `_MIGRATIONS` list: a step only adds, and runs in the same
  transaction as the version bump. A database from a newer `tq` is refused,
  never modified.
- The data directory (ADR-10) is `$XDG_DATA_HOME/<data folder>/` when that is an absolute
  path, otherwise `~/.local/share/<data folder>/`, the names coming from `Settings` (ADR-22), and must
  not be under `/mnt/` (weak locking).
- `announced_utc` marks a task as reminded and is written only in `storage/reminders.py`:
  `clear_reminded` clears it for a rescheduled task, inside the reschedule's transaction, so
  `watch` reminds the task again (ADR-14, consequences). Only `reminders.claim_due_tasks` sets it, and it
  opens the database its own way: it creates no file or folder, never migrates (an older
  database gives nothing; a newer one is refused as every command refuses it), waits only
  `tuning.reminder_busy_timeout_seconds` for a lock (ADR-14 rule 2), reads before it locks, and re-selects the due tasks under `BEGIN IMMEDIATE` before marking
  them; its one SQL predicate must agree with the domain's active rule (ADR-14 rule 1;
  a storage test compares the two for every combination of states).
- `desktop.py` is the only module that starts a program (`subprocess`), for the Windows
  notification; no title is ever part of the script (ADR-14 rules 8 and 9).
- Close the connection if opening fails; tests treat any warning as an error.
- Times are stored as whole UTC seconds (ADR-03); convert to local time only for display.
- The surroundings are read here only (ADR-22 rule 1): environment variables through
  `Environment`, the zone database through `ZoneDatabase`, the configuration file through
  `ConfigurationFile`, the data directory and task database through the database
  modules (`paths`, `connection`, and `failures` for its write-permission check), the state
  home through `Environment.state_home()`, and the trace file and random bytes for a trace's
  run id through `trace_file` (ADR-48), the Google Calendar credentials file
  (`google-calendar.json` in the data folder) through `calendar_credentials`, the downloaded
  client file through `calendar_client_file`, the network through `google_http`, random bytes for the sign-in through
  `calendar_random`, and the
  sign-in redirect on `127.0.0.1` through `calendar_redirect` (ADR-47, ADR-49). A new kind of external read is a decision: raise it. A missing or damaged
  configuration file is a `ConfigurationError` (a `TqError`) naming the file and the
  problem.
- Storage's boundary, what `service` imports (`TaskStore`, `paths.database_path`,
  `paths.database_location`, `reminders.claim_due_tasks`, `failures.DatabaseBusyError`,
  `desktop.WindowsToast`, `Environment`, `ZoneDatabase`, `ConfigurationFile`,
  `paths.data_folder`, `trace_file.trace_target` (and its `TraceTarget`), `append_line`, `new_run_id`, `TraceNotWrittenError`,
  `TraceSettingError`, `calendar_client_file.read_client_file`,
  `calendar_credentials.Credentials`, `CredentialsStore`, `CredentialsDamagedError` and
  `credentials_store`,
  `calendar_random.random_text`, `calendar_redirect.RedirectListener`,
  `google_calendar.GoogleCalendar`, `google_http.GoogleHttp`,
  `google_oauth.GoogleSignIn` and `AUTHORIZATION_ENDPOINT`;
  `test_the_service_reaches_storage_only_through_its_boundary` holds the list), raises
  `TqError` subclasses (`failures.py` for the database; the calendar's in `calendar_failures.py`
  and beside their modules, never `failures.py`, ADR-47 rule 10), never `sqlite3` or `OSError`, and says so in its
  `Raises:` sections; each public method of `TaskStore` and of `TaskChanges` (which the
  service reaches only as `store.changes`), and `reminders.claim_due_tasks`, runs inside
  `reported_as_tq_errors`. `WindowsToast.show` also translates its `OSError`s by hand;
  `claim_due_tasks`'s `db_path.exists()` relies on `database_location` having refused a
  data folder that cannot be searched, itself or through a folder above it
  (settle-database-failures, design D2). Review checks the toast's translation and this
  reliance, not a fitness test.
  Internal modules may let `sqlite3` errors through to it. An error storage cannot name
  (such as `IntegrityError`) is a bug and is left alone (ADR-16). Fitness tests check this.
