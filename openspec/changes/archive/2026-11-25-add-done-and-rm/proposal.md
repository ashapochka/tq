# Proposal

## Why

`tq list` shows every task forever, and there is no way to finish one or take one off the list: the stale duplicate "call dentist" (#1) has to stay. Backlog item B-06 (trigger: "when you want to finish or remove tasks") has fired, and notifications (B-07) cannot be built until a task can be finished.

## What Changes

- `tq done <id>...` marks tasks done and records when. Done tasks leave the default list and are kept.
- `tq rm <id>...` moves tasks to a **bin** instead of deleting them. It asks for no confirmation and prints how to undo it: `removed #1  call dentist  (restore with: tq restore 1)`. Removed tasks leave the default list.
- `tq restore <id>...` takes tasks out of the bin. It does not change whether a task is done: a task that was done stays done.
- `tq list` shows only active tasks (neither done nor in the bin). `tq list --done` and `tq list --bin` show the other two views, most recent first, with the completion or removal time in place of the due time.
- IDs are written `3` or `#3`, and several may be given at once. A call that names an unknown ID, or a done call that names a task in the bin, changes nothing and says why. Repeating a command is harmless and says so.
- The database moves to schema version 3: two new nullable columns, `completed_utc` and `removed_utc`. Existing tasks stay active. Done and removed are independent, so a task can be both.
- Backlog: B-06 is widened to this scope and closed at archive; B-15 (`purge`) and B-16 (reopen a done task) record what is deliberately not included.
- Out of scope: `purge` (B-15), undoing `done` (B-16), `list --all`, notifications (B-07).

## Capabilities

### New Capabilities
- `task-completion`: marking tasks done, recording when, and keeping existing data safe through the schema upgrade.
- `task-removal`: moving tasks to a bin with `rm` and taking them back out with `restore`.

### Modified Capabilities
- `task-list`: the default list shows active tasks only; new `--done` and `--bin` views; the "takes no arguments" requirement becomes "accepts only a view option".

## Impact

- Specs: two new capabilities and `task-list` (delta files in this change).
- Code: `domain` (task state, orderings, errors), `storage` (schema v3, three store operations), `service`, `render`, `cli` (three commands, one option).
- Tests: new Gherkin features for completion and removal, changes to `task_list.feature`, unit and end-to-end tests.
- Docs: README usage and architecture tree.
- Your real database is upgraded in place the first time the new `tq` runs: atomic and tested, but it is your only copy, so the tasks include copying `tq.db` first, with your go-ahead.
