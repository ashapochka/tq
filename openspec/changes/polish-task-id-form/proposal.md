# Proposal

## Why

- `tq 3 done` says `'done' is not a task ID. Write the number, like 3 or #3.`. That tells
  the user to write a number they already wrote, and it does not point to the command they
  meant (B-105).
- `tq 3` and purge's list read inside a write transaction, so they wait for, and can fail
  on, another program's write lock. `tq list` reads without it (B-104).
- The command-line parser's own error lines escape nothing. `unrecognized arguments:`
  prints typed control characters raw, and `ignored explicit argument` quotes with Python's
  `repr` (B-108, from close-spec-gaps' reviews).

## What Changes

- `tq 1 done` (and `undo`, `rm`, `restore`, `purge`, or `dup` after one ID) ends its usage
  error with `tq: to run done on these tasks, write: tq done 1`, exit status 2 as before.
- `tq 3` and purge's list and question no longer wait for another program's write lock.
  Erasing still does.
- A usage error's `unrecognized arguments:` line writes control characters as escapes.
  `argument --done: ignored explicit argument 'don't'` uses single quotes, like every
  other message.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `task-show`: the hint for a command name after the IDs; showing does not wait for a
  writer.
- `task-purge`: its list and question do not wait for a writer.
- `program-help`: the parser's own lines follow the quoting requirement.

## Impact

- Code: `src/tq/cli/` (a new `command_parser.py`, every parser built with it,
  `schedule.py`, `capture_parsers.py`), `src/tq/render/hints.py`,
  `src/tq/domain/quoting.py`, `src/tq/storage/connection.py`, `task_store.py`,
  `erasure.py`.
- Docs: `README.md` (the hint, the package tree), `.claude/rules/architecture.md` (every
  parser is a `CommandParser`).
- Decisions: no ADR; contradicts none (ADR-25 holds).
- Backlog: completes B-105, B-104 and B-108.
- Risks: RK-01 re-measured (a new module on the hook's path).
