# Proposal

## Why

Three modules are close to the 200-line limit that `tests/unit/test_architecture.py`
enforces: `cli/__init__.py` is at 200 of 200, `service.py` at 196 and
`storage/task_store.py` at 196. Each planned user action (purge B-15, reopen B-16, watch
B-07) adds a handler, a service method and a store method of about 20 lines each, so the
next one fails the size test in all three files at once. ADR-16 also sends command hints
into `cli` (B-21). The first architecture audit (H-01, findings 2 and 3) asked for one
split by job instead of splitting one file at a time under pressure, and found that
`service.py` does three jobs: the user actions, the due-text check and the choice of the
real database. Backlog item B-23 records this, and its trigger is the next user action.
The user put B-23 next in the order of 2026-11-27.

## What Changes

- `cli/__init__.py` keeps only the entry point and dispatch: `run`, `main`, the table of
  commands. The handlers move into three modules by job: `cli/capture.py` (`add`, `when`),
  `cli/listing.py` (`list`) and `cli/changes.py` (`done`, `rm`, `restore`). The exit codes
  move to `cli/exits.py`, so the handler modules never import the package root (B-17
  foresaw this circular import).
- `service.py` becomes the package `service/`, one module per job: `service/tasks.py`
  (`TaskService`, the user actions), `service/due_text.py` (`check_due_text`) and
  `service/opening.py` (`open_task_service`, the one place that picks the real database).
- `storage/task_store.py` keeps opening, adding, reading and closing. The state changes
  (`complete`, `remove`, `restore`) move to a new `TaskChanges` class in
  `storage/task_changes.py`, which the store creates on its own connection and offers as
  `store.changes`. The SQL stays in `storage/transitions.py`.
- No behavior changes: no spec, scenario, message, exit code or schema changes. The
  existing behavior and end-to-end suites must pass without any edits.
- Tests change only where code moved: the import lines of `tests/unit/test_service.py`,
  the `store.changes.…` calls in `tests/unit/storage/test_task_store_lifecycle.py`, and
  the two architecture rule tests that read `service.py` and `TaskStore` by name.
- The README package tree and `qa/areas.json` follow the new files.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a refactor: no observable behavior of `tq` changes, so the change sets
`skip_specs: true`.

## Impact

- Code: `src/tq/cli/` (two edited modules, three new), `src/tq/service.py` (becomes
  `src/tq/service/` with four files), `src/tq/storage/task_store.py` (edited) and
  `src/tq/storage/task_changes.py` (new).
- Tests: the three files above, and (corrected during review) `tests/unit/storage/test_failures.py`. No feature file, step or end-to-end test changes.
- Docs and configuration: `README.md` (tree), `qa/areas.json` (the service path); corrected
  during review: `.claude/rules/storage.md` and `.claude/rules/architecture.md` (the
  translation rule covers `TaskChanges`; layer markers re-export nothing), `BACKLOG.md`
  (B-40's trigger, B-21's why, the new B-43) and ADR-04's origin and consequences at archive.
  `STRUCTURE.md` and `docs/team/profile.md` name none of the moved files and do not change.
- Backlog: B-23, B-17
- Related, not completed: B-40 has a trigger "before B-23 moves modules". This change
  edits neither `STRUCTURE.md` nor the profile's Paths, so it stays separate (open
  question at G1). B-21 later moves the title-first hint out of `check_due_text` into
  `cli` (ADR-16); this change does not touch wording.
- Decisions: none. The split follows ADR-04 (layers, the size limit, services receive
  their store) and ADR-16 (`check_due_text` keeps its hint in `service` until B-21).
  No accepted decision is contradicted.
- No dependency, database or schema change.
