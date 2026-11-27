---
paths:
  - "src/tq/**"
---

# Code structure

Layers, dependencies pointing inward only (ADR-04):
`cli` -> `render`, `service`, `domain`; `service` -> `storage`, `domain`;
`storage` -> `domain`. The package tree and each module's job are in the
README "Architecture" section: update it together with the code (a unit test
checks the files match).

- `domain`: stdlib only, pure, no I/O (no `print`, `input`, `sys`, `os`, `sqlite3`).
- `storage`: the only layer that touches the disk or `sqlite3`.
- `service`: one method per user action; never imports `cli`, `argparse`, `sys`.
- `render`: pure text builders; returns strings, never prints.
- `cli`: the only module that reads arguments or stdin, prints, or exits.
  It never imports `sqlite3` or `tq.storage`.
- If a change needs a forbidden import, stop and raise it. Do not add it.
  `tests/unit/test_architecture.py` enforces these rules.
- The reasons behind these rules are the accepted decisions in
  `docs/architecture/decisions/`. A change that contradicts one stops and raises
  it: a decision is superseded by a new record, never edited into its opposite.

## Design judgment (no tool checks these)

- Plain functions for transformations (parsing, validation); objects where
  state needs protecting (a connection, a service holding its store). Value
  objects are frozen.
- SOLID in a small way: one reason to change per module, dependencies passed
  in through constructors, no inheritance for code reuse.
- Do not over-abstract: no ABC, `Protocol`, factory, registry or plugin
  mechanism until two concrete uses exist; no single-method stateless classes.
- A layer package's `__init__.py` (`domain`, `storage`, `service`) is a marker: a
  docstring that re-exports nothing, so each name is imported from the module that
  holds it (`tests/unit/test_architecture_rules.py`). Code in an `__init__.py` is the
  exception and is its package's entry point: `tq` (`COMMAND_NAME`), `cli` (`run`,
  `main`, dispatch) and `domain/due` (`parse_due`).
- Modules 200 lines or less (`tests/unit/test_architecture.py` enforces it),
  functions about 25 or less. Split by job, not by size alone.
- Every public module, class, function and method has a Google-style
  docstring (purpose, arguments, returns, raises, caller obligations). Ruff
  checks its presence on `src/`. Comments explain why, never what.
- Name each module after its layer and job so the tree reads on its own.
- A comment that defers work is written `TODO(B-nn)` and names an open item in
  `BACKLOG.md`; `tests/unit/test_backlog.py` rejects any other TODO.
