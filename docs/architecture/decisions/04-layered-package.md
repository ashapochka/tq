# ADR-04 A layered package with dependencies pointing inward only
- status: accepted
- date: 2026-11-24
- origin: add-task-command, add-task-list, split-oversized-modules, split-cli-service-store

## Context

The code should read from its tree: someone can say which file holds "how a due
time is parsed" or "where the database is set up" without searching.

## Decision

Four layers, named for their job, with dependencies pointing inward only: `cli`
depends on `render`, `service` and `domain`; `service` on `storage` and `domain`;
`storage` on `domain`. `domain` is pure and uses only the standard library;
`storage` is the only layer that touches the disk or `sqlite3`; `render` builds
text and never prints; `cli` alone reads arguments, prints and exits. Modules stay
at 200 lines or less. Services receive their store through the constructor.
`tests/shared/unit/test_architecture.py` enforces the import rules and the size limit.
The README "Architecture" section holds the tree, and a test checks it matches the
files.

## Options considered

| Option | Why not |
|---|---|
| An abstract `Repository` interface between service and storage | Only one implementation exists; a `Protocol` can be added in a small change when a second implementation or a test double needs one |

## Consequences

- `render` was added as a presentation module so `cli` stayed under the size limit
  (add-task-list). `cli` became a package and `storage` was split into connection,
  schema and store modules when `cli.py` and `task_store.py` passed 200 lines
  (split-oversized-modules).
- `service` became a package with one module per job, and `cli` and `storage` were split by
  job when all three crowded modules neared 200 lines (split-cli-service-store):
  `cli/__init__.py` only dispatches and the handlers are grouped by job; the state changes
  are `TaskChanges`, which the service reaches only as `store.changes`, so it still receives
  one store; layer markers (`domain`, `storage`, `service`) re-export nothing, which a
  fitness test checks.
- The tests check imports only. They do not check what crosses a boundary, such as
  exception types or data shapes.
- 2026-11-27: what counts as touching the disk is now stated: environment variables, the
  zone database, files and package data are read only in `storage`, through plain classes
  that `service` calls; a fitness test keeps it so (ADR-22).
