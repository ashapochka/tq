# Design

## Context

Builds on the three archived changes (layers, package tree, dependency rules, test layers and quality gates as defined in the README "Architecture" and "Development" sections). `TaskStore` can only write (`add`); `Task` already carries id, title, due, created and priority. `cli.py` is 204 lines, at the project's size guideline, and already holds the due-time formatting used by `add` and `when`. See proposal.md for motivation.

## Goals / Non-Goals

**Goals:**
- Read the stored tasks and show them most urgent first, in a stable, easy-to-scan table.
- No schema change, no migration, no change to any stored task.
- Keep `cli.py` under the size guideline and keep the formatting testable without a terminal.

**Non-Goals:**
- Finishing or removing tasks, filtering, other orders, machine-readable output, notifications.

## Decisions

### Where each piece lives

```
storage/task_store.py   all_tasks() -> list[Task]        read every row, ordered by ID
domain/task.py          Task.is_overdue(now) -> bool     due is not None and due <= now
domain/ordering.py      sort_by_urgency(tasks) -> list[Task]
service.py              TaskService.list_tasks() -> list[Task]   store.all_tasks(), then sort
render.py   (new)       format_due, format_confirmation, format_task_table   pure text builders
cli.py                  the `list` command: parse (no arguments), call, print
```

- **Ordering is a domain rule**, a pure function with its own tests, not a SQL `ORDER BY`. The sort key is `(priority, due is None, due, id)`: priority is already numbered 1 to 3 with 1 most urgent, `due is None` puts tasks without a due time after dated ones, and `id` breaks ties. The store returns rows in ID order and knows nothing about urgency.
- **`is_overdue` is a method of `Task`**: it is a rule about a task and the clock, it needs no state beyond the task, and it keeps "due now counts as overdue" in one place. `now` is passed in, as everywhere in the domain.
- **A new module `render.py`** (presentation layer, pure: it returns strings and does no I/O) takes over `_format_due` and `_confirmation` from `cli.py` (a behavior-preserving move) and adds `format_task_table(tasks, now)`. Without it `cli.py` would pass 250 lines. `cli.py` stays the only module that prints. `render` may import the domain only; the architecture test gets a rule for it.

### The table

One line per task, four columns separated by two spaces: `#<id>`, priority (`high`, `low`, or `-` for medium), due or `-`, title. The first three columns are left-aligned and padded to the widest entry; the title is last and is never padded, so no line ends with a space. The due cell is the same `Wed 25 Nov 09:00` text as the `add` confirmation, followed by ` (overdue)` when `Task.is_overdue(now)`. Medium shows as `-` here, unlike the `add` confirmation which leaves medium out, because a column needs a placeholder to stay aligned. There is no header line: with four self-explanatory columns it would only add noise, and it keeps the output easy to feed to other tools.

Empty list: `No tasks.` (no table, exit 0).

### Reading from the store
`all_tasks()` runs one `SELECT` and builds `Task` values; priority numbers become `Priority` members (the database `CHECK` guarantees 1 to 3) and epoch seconds become UTC datetimes, mirroring what `add` already returns. It loads everything into memory, which is right for a personal task list and keeps ordering in the domain.

### `list` opens the store like every other command
Opening a `TaskStore` takes the write lock briefly (to check or upgrade the schema), so `list` can wait for a writer in another terminal, up to the existing 5-second limit, and it upgrades an old database on first open. It never changes a task, which is what the spec promises ("Listing changes nothing" is about the tasks). A read-only open that skips the schema check was considered and rejected for now: it would be a second way of opening the database to test and keep in step, for a gain nobody can feel at this size. A first-ever `list` creates the (empty) database, as `add` does.

### Command line
`list` takes no arguments: its parser has none, so any extra word is a usage error (exit 2) from the existing machinery. Top-level help gains a line for it.

### Test strategy
- **Behavior:** one Gherkin scenario per spec scenario (18), in `tests/features/task_list.feature`, same names as the spec. Setup uses the real `tq add` commands (`Given the user has added ...`), so the tests cannot drift from what `add` stores. Two small new steps: the clock moving forward, and checking the order of titles. Exact output lines are asserted where the spec gives them.
- **Unit:** `domain/ordering.py` and `Task.is_overdue` with table-driven cases (every tie-break, equal due times, due exactly now, one second either side); `render.format_task_table` on hand-built tasks (widths, `-` placeholders, overdue marker, year rule, long and odd titles, no trailing spaces); `TaskStore.all_tasks` (empty, ID order, every field round-trips, a task from an upgraded version 1 database reads as medium priority); `TaskService.list_tasks`; the CLI (`No tasks.`, exit codes, extra argument, nothing written to stderr).
- **End-to-end:** the installed `tq` with a mix of tasks added through real commands, listed twice for the same output; `list` running while another process adds; the usage error.
- Lint, typing, docstring, architecture (with the new `render` rule) and coverage gates apply unchanged.

## Risks / Trade-offs

- [Medium priority shown as `-` in `list` but omitted in the `add` confirmation looks inconsistent] → Each is the clearer choice for its own context (a column needs a placeholder; a one-line confirmation reads better without noise); both are written down in the README.
- [`list` shows everything forever until `done` exists] → Accepted and stated in the proposal; the later change that finishes tasks modifies the list requirements to hide finished ones.
- [A very large task list is slow to print] → Not a concern for a personal tracker; paging or limits can come with filtering.
- [Moving the formatting out of `cli.py` could change `add` or `when` output by accident] → It is a pure move done first, covered by the existing 67 behavior scenarios and the CLI unit tests before anything new is added.
- [`list` waits on a concurrent writer for up to 5 seconds] → The same limit every command has; a write is a few milliseconds, so the wait is not noticeable in practice.
