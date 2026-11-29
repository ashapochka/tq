# ADR-08 Done and removed are independent timestamps
- status: accepted
- date: 2026-11-25
- origin: add-done-and-rm

## Context

A task can be done and then removed, and restoring it should not make it undone.

## Decision

A task has two nullable timestamps, `completed_utc` and `removed_utc` (schema
version 3). It is done when `completed_utc` is set, in the bin when `removed_utc`
is set, and active when neither is. The two are independent: `restore` clears only
`removed_utc`, `rm` on a done task keeps it done, and `done` on a task in the bin is
refused. The commands are idempotent, and a call naming several IDs is all or
nothing for errors.

## Options considered

| Option | Why not |
|---|---|
| One `state` column | Cannot represent done-then-removed |
| A separate bin table | A restore must re-insert under the same ID, views need a union, and there are two schemas to migrate |

## Consequences

- `undo` (reopen-and-purge) clears only `completed_utc`, so a task done by mistake returns
  as it was; the two timestamps stay independent.
- A later `watch` for notifications must announce only active tasks (B-07).
