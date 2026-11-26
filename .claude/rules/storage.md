---
paths:
  - "src/tq/storage/**"
---

# Storage rules

- SQLite in WAL mode (ADR-02), `synchronous=FULL`, busy timeout 5 s. Every change is one
  explicit `BEGIN IMMEDIATE` transaction through `connection.transaction`; a crash
  leaves all of it or none of it.
- Switching to WAL can fail with "database is locked" without waiting for the
  busy timeout; `connection.open_connection` retries. Keep that retry.
- `AUTOINCREMENT` on task IDs so IDs are never reused (ADR-07): removing a task only moves it
  to the bin (`removed_utc`), nothing is deleted.
- Schema version (ADR-06) is `PRAGMA user_version`, set from `SCHEMA_VERSION`. Migrations are the
  numbered `_MIGRATIONS` list: a step only adds, and runs in the same
  transaction as the version bump. A database from a newer `tq` is refused,
  never modified.
- The data directory (ADR-10) is `$XDG_DATA_HOME/tq/` or `~/.local/share/tq/` and must
  not be under `/mnt/` (weak locking). `announced_utc` is reserved for
  notifications and unused.
- Close the connection if opening fails; tests treat any warning as an error.
- Times are stored as whole UTC seconds (ADR-03); convert to local time only for display.
