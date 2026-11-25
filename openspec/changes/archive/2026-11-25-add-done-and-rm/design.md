# Design

## Context

See proposal.md for motivation. Facts from the code and specs as they are:

- Schema is version 2: `tasks(id AUTOINCREMENT, title, due_utc, created_utc, announced_utc, priority)`. Migrations are `_MIGRATIONS`, a tuple with one statement per version step; a step only adds and runs in the same transaction as the version bump (`storage/schema.py`).
- `TaskStore` has `add`, `all_tasks`, `close`; every write is one `BEGIN IMMEDIATE` transaction (`storage/connection.py`). `Task` is a frozen dataclass with `is_overdue`. `sort_by_urgency` orders tasks; `render.format_task_table` prints the list; `service.list_tasks` returns tasks urgency-sorted.
- Module sizes after `split-oversized-modules`: `cli/__init__.py` 135, `cli/parsers.py` 83, `render.py` 101, `service.py` 133, `storage/task_store.py` 134; a test fails any module over 200 lines.
- The installed `tq` is an editable install of this repository, so the first run of the new code on your real database upgrades it, in place.
- `tq add` shows `#<id>` in its confirmation and the list shows `#<id>` at the start of each line; an unquoted `#3` is a shell comment, so the `#3` form needs quotes.

## Goals / Non-Goals

**Goals:**
- Finish tasks and take them off the list without losing anything, and make removal undoable so it needs no confirmation.
- Keep the default list uncluttered, with retrospective views on request.
- Keep every change atomic, as `add` is.

**Non-Goals:**
- `purge` (B-15) and reopening a done task (B-16).
- Notifications (B-07), `list --all`, searching or editing tasks.

## Decisions

**Two nullable timestamps, not a state column or a second table.** `completed_utc` and `removed_utc` (both `INTEGER`, nullable) added in schema version 3. A task is *done* when `completed_utc` is set, *in the bin* when `removed_utc` is set, *active* when neither is. The two are independent, which is what lets `restore` leave a done task done and the bin remember that a task was done. Rejected: one `state` column (cannot represent done-then-removed), a separate `bin` table (restore must re-insert under the same ID, views need a union, two schemas to migrate). Migration step version 2 to 3 is two `ALTER TABLE ... ADD COLUMN` statements; `_MIGRATIONS` entries become tuples of statements so one version step can hold both, run in the same transaction as the bump.

**Domain.** `Task` gains `completed: datetime | None` and `removed: datetime | None`, with `is_done`, `is_removed` and `is_active`. `sort_by_urgency` is unchanged and applies to active tasks. New orderings `sort_by_completion` and `sort_by_removal` (latest first, then highest ID first). Two new `TqError` subclasses with user-facing messages: `UnknownTaskError` (names the missing IDs: `no task #7`) and `TaskInBinError` (`task #1 is in the bin; restore it first with: tq restore 1`). IDs are parsed by a pure function `parse_task_ids(words)` accepting `3` and `#3`, rejecting anything else with a usage error.

**Store: three operations, each one transaction, each checking before changing.** `complete(ids, now)`, `remove(ids, now)` and `restore(ids)` run in `BEGIN IMMEDIATE`, read every named task, raise `UnknownTaskError` if any is missing (and, for `complete`, `TaskInBinError` if any is in the bin) before writing anything, and then update only the tasks that are not already in the target state. They return, for each ID in the order given, the task as it is afterwards and whether it changed, as a small frozen value object `Outcome(task, changed)`. The value object has three uses (complete, remove, restore), which satisfies the two-uses rule; no class hierarchy or abstraction beyond it.

**Service and render.** `TaskService` gets `complete_tasks`, `remove_tasks`, `restore_tasks` (each takes IDs and the current time, returns outcomes) and `list_tasks(view)` where the view is one of `active`, `done`, `bin`; filtering and ordering use the domain predicates and sort functions. `render` gets `format_outcome` lines (`done #1  buy milk`, `removed #1  buy milk  (restore with: tq restore 1)`, `restored #1  buy milk`, and the idempotent messages `#1 is already done`, `#1 is already in the bin`, `#1 is not in the bin`), and a generalized table builder that takes which time to show in the third column (due, completed or removed, with ` (done)` for a done task in the bin view) while reusing the column-alignment code. Empty messages: `No tasks.`, `No done tasks.`, `Nothing in the bin.`.

**CLI.** Three handlers in `cli/__init__.py` (`done`, `rm`, `restore`) and their parsers in `cli/parsers.py`; `list` gains a mutually exclusive `--done` / `--bin` group, so both together is a usage error from argparse. The top-level help lists the new commands. Exit codes follow the existing scheme (1 refused, 2 usage).

**Size budget.** Estimated additions: `cli/__init__` +45, `parsers` +30, `render` +50, `service` +40, `task_store` +60 (to about 194, close to the 200-line test). If `task_store.py` would pass 200, its epoch helpers (`_to_epoch`, `_from_epoch`) move to a new `storage/epoch.py` first; the size test decides, and the README tree test keeps the tree honest.

**Behavior when states combine.** `rm` on a done task works and keeps it done. `restore` clears only `removed_utc`. `done` on a task in the bin is refused. `done`, `rm` and `restore` are idempotent. A call naming several IDs is all or nothing for errors; idempotent no-ops in the same call are reported and do not block the rest.

**Notifications (B-07).** `announced_utc` is untouched. A later `watch` must announce only active tasks; stated here so the specs for B-07 start from it.

**Test strategy per layer.**
- Unit: domain (state predicates, orderings, `parse_task_ids`, the new errors), `render`, `service`, the CLI parsers, and the store, including a v2 to v3 migration from a hand-built version 2 database (a new `build_version_2_database` test helper next to `build_version_1_database`), atomic refusal of a call with a bad ID, and an interrupted migration.
- Behavior (Gherkin): `tests/features/task_completion.feature`, `task_removal.feature` and the changed `task_list.feature`, one Gherkin scenario per spec scenario with the same name; a new set-up step, "the user has run" followed by a command in backticks.
- End-to-end: the installed `tq` through add, done, rm, restore, and the three list views in a temporary data directory.
- Every strengthened or new scenario is checked by mutation (break the code, see that scenario fail, restore).

**Tools and gates.** ruff check and format (style, docstrings on `src/`), mypy strict on `src/` (new frozen value object and functions fully typed), pytest with the 90% floor (suite is at 100% branch coverage and should stay there), the traceability script (every new scenario must have a Gherkin twin), `openspec validate --strict`, the backlog test (B-06 closes at archive; B-15 and B-16 are already added).

**Package tree additions.** `domain/task.py` (extended), `domain/ordering.py` (extended), `domain/errors.py` (two classes), `domain/task_ids.py` (`parse_task_ids`), `storage/schema.py` (v3), `storage/task_store.py` (three operations), `service.py`, `render.py`, `cli/__init__.py`, `cli/parsers.py`. The only new module is `domain/task_ids.py`; dependency rules are unchanged and covered by the layering test. The README tree and usage section are updated in the same change.

**Real-database upgrade.** The tasks include a step to copy `tq.db` (and any WAL files) before the first run of the new `tq` on the real data, done only with your go-ahead. The upgrade itself is the same atomic, tested pattern as version 1 to 2.

## Risks / Trade-offs

- [`rm` never erases, so something private cannot be removed] -> `purge` is B-15 with a trigger; mention it in the README so the limit is known.
- [The `#3` form is a shell comment when unquoted] -> accepted and documented; plain `3` is the normal form.
- [A done task cannot be reopened] -> B-16; `restore` deliberately does not do it.
- [`task_store.py` close to the 200-line limit] -> the epoch helpers move out first if needed; the size test decides.
- [Behavior depends on the state combination] -> scenarios cover done-then-removed, restore of a done task, and repeats; the store checks before it writes.
- [Spec text drifting from the Gherkin] -> the traceability script and a `/spec-review add-done-and-rm` run before any test is written.
