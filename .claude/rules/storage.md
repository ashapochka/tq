---
paths:
  - "src/tq/storage/**"
---

# Storage rules

- SQLite in WAL mode (ADR-02), `synchronous=FULL`, busy timeout from `Settings`
  (`tuning.busy_timeout_seconds` in `src/tq/config.toml`, ADR-22). Every change is one
  explicit `BEGIN IMMEDIATE` transaction through `connection.transaction`; a crash
  leaves all of it or none of it.
- Switching to WAL can be refused at once as locked (`failures.is_locked`; SQLite says
  "database is locked") without waiting for the busy timeout;
  `connection.open_connection` retries. Keep that retry.
- Recognize an SQLite failure by its primary result code, through `failures.primary_code`
  or `failures.is_locked`: not by `sqlite_errorcode` directly (extended codes would not
  match) and never by its message text, which can change between versions. An error
  without a code is left alone (ADR-16 rule 3).
- `AUTOINCREMENT` on task IDs, so IDs are never reused, not even after a purge (ADR-24 rule
  1). `rm` only sets `removed_utc`. Only `erasure.py` deletes rows, and only tasks in the
  bin, after `check_all_in_bin` inside the transaction (ADR-24 rules 3 and 5; fitness test
  in `tests/unit/test_architecture_rules.py`).
- Schema version (ADR-06) is `PRAGMA user_version`, set from `SCHEMA_VERSION`. Migrations are the
  numbered `_MIGRATIONS` list: a step only adds, and runs in the same
  transaction as the version bump. A database from a newer `tq` is refused,
  never modified.
- The data directory (ADR-10) is `$XDG_DATA_HOME/<data folder>/` when that is an absolute
  path, otherwise `~/.local/share/<data folder>/`, the names coming from `Settings` (ADR-22), and must
  not be under `/mnt/` (weak locking). `announced_utc` is reserved for
  notifications and unused.
- Close the connection if opening fails; tests treat any warning as an error.
- Times are stored as whole UTC seconds (ADR-03); convert to local time only for display.
- The surroundings are read here only (ADR-22 rule 1): environment variables through
  `Environment`, the zone database through `ZoneDatabase`, the configuration file through
  `ConfigurationFile`, and the data directory and task database through the database
  modules (`paths`, `connection`, and `failures` for its write-permission check). A new kind of external read is a decision: raise it. A missing or damaged
  configuration file is a `ConfigurationError` (a `TqError`) naming the file and the
  problem.
- Storage's boundary, what `service` imports (`TaskStore`, `paths.database_path`,
  `Environment`, `ZoneDatabase`, `ConfigurationFile`), raises
  `TqError` subclasses (`failures.py`), never `sqlite3` or `OSError`, and says so in its
  `Raises:` sections; each public method of `TaskStore` and of `TaskChanges` (which the
  service reaches only as `store.changes`) runs inside `reported_as_tq_errors`.
  Internal modules may let `sqlite3` errors through to it. An error storage cannot name
  (such as `IntegrityError`) is a bug and is left alone (ADR-16). Fitness tests check this.
