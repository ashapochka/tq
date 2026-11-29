# ADR-07 IDs are never reused and removing a task moves it to a bin
- status: superseded
- date: 2026-11-25
- origin: add-task-command, add-done-and-rm
- superseded-by: ADR-24

## Context

Tasks are referred to by number, and a removed task should be recoverable without
asking the user to confirm every removal.

## Decision

Task IDs use `AUTOINCREMENT`, so the ID of a removed task is never given to a new
one. `tq rm` moves tasks to a bin (it sets `removed_utc`) with no confirmation and
prints how to undo it (`restore with: tq restore N`); nothing is deleted. `tq
restore` takes a task out of the bin. The default list shows active tasks only.
Erasing for good, `purge`, is deliberately not built (B-15).

## Options considered

| Option | Why not |
|---|---|
| Delete the row on `rm` | Not recoverable; a confirmation would be needed on every removal |

## Consequences

- Nothing can be erased, including a task with something private in it, until
  `purge` exists (B-15).
- Plain `INTEGER PRIMARY KEY` can reuse the ID of the most recently deleted row,
  which is why `AUTOINCREMENT` is deliberate (add-task-command).
- The bin grows without limit; B-15 is triggered at about 100 items.
