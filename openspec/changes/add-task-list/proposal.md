# Proposal

## Why

`tq` can store tasks but cannot show them: today the only way to see what is stored is to open the database file with another program. A tracker you cannot read back is not usable, and the later notification work needs the same "what is coming up" view. A read-only `list` is the smallest step that fixes this, with no schema change and no risk to stored data.

## What Changes

- New command `tq list`: prints one line per stored task with its ID, priority, due time and title, in that order.
- Order is most urgent first: priority (high, medium, low), then soonest due time (tasks with no due time last), then ID.
- Due times use the same local-time form as the confirmation after `add`: weekday, day, month, the year only if it is not the current year, and the time (`Wed 25 Nov 09:00`).
- A task whose due time is now or earlier is marked `(overdue)`.
- Columns are padded so the titles line up. Medium priority and a missing due time are shown as `-`.
- With no tasks it prints `No tasks.` and succeeds.
- The command takes no arguments and never changes anything.

Assumptions made here, open to correction: the default order is priority first and then due time (rather than due time first); medium priority is shown as `-` in the list although the `add` confirmation leaves it out; the list shows every task, because there is no way to finish or remove a task yet.

Out of scope: finishing or removing tasks (`done`, `rm`), filtering, other sort orders, machine-readable (JSON) output, and notifications. Once tasks can be finished, a later change will hide finished tasks from this list.

Depends on: nothing pending. The `task-capture` and `task-priority` specs are in place.

## Capabilities

### New Capabilities
- `task-list`: Showing the stored tasks in a fixed, most-urgent-first order, with local due times, overdue marking and aligned columns, without changing anything.

### Modified Capabilities
<!-- None: no existing requirement changes. -->

## Impact

- `domain/task.py` gains `Task.is_overdue(now)`; a new `domain/ordering.py` holds the ordering rule as a pure function.
- `storage/task_store.py` gains one read method, `all_tasks()`.
- `service.py` gains `TaskService.list_tasks()`.
- `cli.py` gains the `list` command and its table formatting; the due-time formatting already used by `add` and `when` is reused.
- README: a line in Usage. No new dependencies, no schema change, no migration.
