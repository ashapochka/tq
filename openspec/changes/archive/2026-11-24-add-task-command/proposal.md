# Proposal

## Why

There is no task tracker yet. The first useful behavior is capturing a task, optionally with a due time, from the terminal with minimal typing. Everything later (listing, completing, terminal notifications) builds on tasks being stored reliably, so this change also fixes the storage foundation.

## What Changes

- Add a minimalist command-line tool, `tq` (the name lives in one constant and can be changed later), with a single subcommand: `tq add`.
- `tq add <words...>` creates a task whose title is all non-option words, so no quoting is needed. `tq add` with no title prompts for one interactively.
- `--due` optionally schedules the task. Accepted forms: `YYYY-MM-DD HH:MM`, relative `+30m` / `+2h` / `+1d`, and time-only `HH:MM` (today if still in the future, otherwise tomorrow).
- Invalid input (empty title, unparseable or past due time) is rejected with a clear message and nothing is written.
- Tasks are persisted in a SQLite database (WAL mode) on the Linux filesystem so a crash or interrupt cannot leave a partial or corrupt record. Due times are stored in UTC and displayed in local time. Task IDs increase monotonically and are never reused.

Out of scope: terminal notifications (prompt hook, `tq watch`, daemon), list/done/delete commands, free-text dates such as "tomorrow at 9".

## Capabilities

### New Capabilities
- `task-capture`: Creating tasks from the command line, including title entry, optional due-time parsing and validation, and durable, atomic storage of the task.

### Modified Capabilities
<!-- None: no specs exist yet. -->

## Impact

- New Python package and `tq` entry point (stdlib only: `sqlite3`, `argparse`, `datetime`), kept light on imports for fast startup.
- New data file under `~/.local/share/tq/` (Linux filesystem, not `/mnt/c`, for reliable locking under WSL).
- No existing code or specs are affected. Later notification work is expected to reuse a shared "claim due-and-unannounced tasks atomically" function, so the schema should leave room for an announced marker, but that behavior is not part of this change.
