# Proposal

## Why

Once a task is added, its due time cannot change (B-95, the user, 2026-11-30). A meeting
that moves, or a reminder snoozed to tomorrow, means removing the task and adding it again
under a new ID. A recurring chore cannot be repeated without typing it out again.

## What Changes

- **`tq <ID>... --due <value>`** gives active tasks a new due time, all or nothing. It takes
  any due value `add` accepts, read the same way and refused with the same messages, and
  also `none` (any letter case) to remove the due time. It prints `rescheduled #<id>
  <title>` with the priority and `(due <time>)` or `(no due time)`, one line per task. A
  done task or one in the bin is refused with how to bring it back (`tq undo`, `tq
  restore`). The reminded mark is cleared, so `tq watch` reminds the task again at its new
  time.
- **`tq <ID>...`** without `--due` shows the named tasks, one line each in the layout of
  `tq list`, with `(done)`, `(in the bin)` or `(done, in the bin)` after the due time of a
  task that is not active.
- **`tq dup <ID> [--due <value>]`** adds a copy of a task in any state, with the same title
  and priority, as a new active task. The copy's due time comes from `--due`; without it,
  or with `none`, the copy has none. It confirms with `add`'s line.
- **`tq --help`** lists `dup` and the task ID form; `tq 1 --help` and `tq dup --help` show
  their usage. A first word that is a task ID is no longer an unknown command.

## Capabilities

### New Capabilities

- `task-show`: the command form that starts with task IDs, and showing those tasks.
- `task-rescheduling`: giving active tasks a new due time, or none, with `--due` in that
  form.
- `task-duplication`: the `dup` command.

### Modified Capabilities

- `program-help`: the help lists `dup` and the task ID form; a task ID as the first word is
  not an unknown command.
- `task-reminders`: a task is reminded once per due time it is given.

## Impact

- Code: `src/tq/cli/` (dispatch, `parsers.py`, new `schedule.py`), `src/tq/render/`
  (`results.py`, `table.py`, `hints.py`), `src/tq/service/` (`tasks.py`, `due_text.py`),
  `src/tq/domain/` (`task_ids.py`, `state_rules.py`, `errors.py`), `src/tq/storage/` (new
  `rescheduling.py`, `task_store.py`, `task_changes.py`). No schema change: the reminded
  mark is an existing column.
- Docs: `README.md` usage and package tree.
- Decisions: no ADR needed (design, "ADR candidates"); ADR-25 is kept by placing the new
  parsers in the shared `cli/parsers.py`. Contradicts no accepted ADR: ADR-07 (IDs never
  reused) holds, since `dup` takes a new ID; ADR-14 keeps the reminded mark where it is.
- Backlog: completes B-95.
- Risks: none above low (design, "Risks").
