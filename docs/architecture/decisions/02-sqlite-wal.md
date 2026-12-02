# ADR-02 SQLite in WAL mode, one explicit transaction per change
- status: accepted
- date: 2026-11-24
- origin: add-task-command

## Context

A crash or interrupt must leave a task whole or absent, and two terminals may
write at once. The write rate is tiny, so durability matters more than speed.

## Decision

Tasks live in one SQLite file in WAL mode with `synchronous=FULL` and a busy
timeout of 5 seconds. Every change runs as one explicit `BEGIN IMMEDIATE`
transaction through `connection.transaction`, rolled back on any exception
including Ctrl-C. Switching to WAL can fail at once with "database is locked"
when several new processes open a new file together, so `enable_write_ahead_log` retries
the switch for as long as a write may wait.

## Options considered

No alternatives were recorded.

## Consequences

- 2026-12-02, polish-task-id-form: reads that need one snapshot use `read_transaction`
  (deferred `BEGIN`); they never write, and the change that follows checks again under
  `BEGIN IMMEDIATE`.
- A crash leaves all of a change or none of it, covered by a kill-mid-write test
  and multi-process tests.
- The first-run race was found by an end-to-end test (20 failures in 240 concurrent
  first runs); the retry must be kept (`.claude/rules/storage.md`).
- Weaker locking on the Windows drives is why the data directory is restricted
  (ADR-10).
