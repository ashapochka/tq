# Proposal

## Why

`tq` has no way back from two mistakes and no way to erase anything:

- **B-16**: `done` cannot be taken back. `restore` only takes a task out of the bin, so a
  task marked done by mistake cannot return to the active list.
- **B-15**: `rm` only moves a task to the bin (ADR-07), so nothing can be erased, not even
  a task with something private in it, and the bin grows without limit.
- **B-49**: the rule that a task in the bin cannot be marked done lives only in
  `storage/transitions.py`. Undo and purge add two more such rules, which would give
  storage a second reason to change.
- **B-52** (added by the user at G1): the removal, completion and priority specs have known
  gaps:
  - `rm` and `restore` lack the boundaries `done` has: exactly 1000 IDs, text that is not
    an ID, leading zeros, thousands of digits;
  - no spec says what a repeated ID, ID `0` or a mix of states in one command gives;
  - `rm` and `restore` with a closed output pipe are not covered;
  - ID non-reuse is stated twice;
  - the bin-view phrase is wrong;
  - task-priority's Purpose names reminders;
  - the attached priority forms are not covered.

## What Changes

- **`tq undo <ID>...`** (the user's name for it, at the PROPOSE interview) puts done tasks
  back on the active list as they were before `done`, with their priority and due time. It
  prints `undone #<id>  <title>` per task. A task that is not done gets `#<id> is not done`
  and exit 0. A task in the bin is refused with "restore it first", as `done` refuses one.
  It is all or nothing, with the same ID rules and 1000-ID limit as `done`.
- **`tq purge <ID>...`** and **`tq purge --all`** erase tasks in the bin for good. Purge
  first lists the tasks as `list --bin` does and asks `Erase <n> task(s) for good? [y/N]`.
  Only `y` or `yes` erases. Any other answer, an empty line or the end of input prints
  `Nothing erased.` and exits 1. `--yes` (`-y`) skips the question. Without `--yes`, when
  standard input is not a terminal, purge refuses and erases nothing. A named task that is
  not in the bin is refused ("remove it first with: tq rm <id>") and nothing is erased. A
  task that leaves the bin while the question waits is not erased. `--all` on an empty bin
  prints `Nothing in the bin.` and exits 0. An erased task's ID is never given to a new task.
- **`tq --help`** lists `undo` and `purge`.
- **The task-state rules move to a pure domain module.** "No task in the bin" (for `done`
  and `undo`) and "every task in the bin" (for `purge`) become pure checks that storage
  calls inside its transaction. Only the predicate moves, not the read-check-write.
- **The spec gaps of B-52 are closed** with scenarios of today's behavior, checked on a
  throwaway database at G1:
  - a repeated ID gives one line and counts towards the 1000-ID limit each time it is
    given;
  - ID `0` is an unknown ID;
  - a command naming tasks in mixed states changes each task it can and says so for the
    others, one line per task in order;
  - `rm` and `restore` get `done`'s boundaries;
  - a closed output pipe is covered for `undo`, `rm`, `restore` and `purge` (a `purge` cut
    off before its question erases nothing);
  - ID non-reuse is owned by task-capture;
  - the bin keeps the title and shows the removal time;
  - `-p3`, `-phigh`, `-p=high` and `-pp` are usage errors with the title hint;
  - the task-priority Purpose says "the task list".

  The new commands follow the same rules.
- **The service gets one way to add a task (B-62).** The new methods would take
  `service/tasks.py` past the 200-line module limit. So `NewTask` and `check_new_task` move
  to `service/new_task.py`, and `TaskService.add_task` is removed: no source code calls it,
  and its tests use the two steps that `add` uses. B-62's trigger fires anyway, since this
  change edits how `service/tasks.py` adds a task.

## Capabilities

### New Capabilities

- `task-purge`: erasing tasks from the bin for good with `purge`: the question, `--yes`, a
  declined or interrupted purge, no terminal, tasks not in the bin, the races while it
  asks, an empty bin, unknown IDs, bad command lines and the ID limit. It is kept apart
  from task-removal, whose bin is reversible (second spec review, F-08).

### Modified Capabilities

- `task-completion`: `undo`, its harmless repeat, its bin refusal, unknown IDs and the ID
  limit.
- `task-removal`: a removed task is kept until it is purged; B-52's scenarios for `rm` and
  `restore`.
- `program-help`: the command list names `undo` and `purge`.
- `failure-reporting`: a closed output pipe for `undo`, `rm`, `restore` and `purge` (B-52).
- `task-capture`: ID non-reuse names removed and erased tasks; attached priority forms are
  dash words (B-52).
- `task-priority`: its Purpose says "the task list" (B-52; a Purpose edit only, no delta).
- `task-completion` and `task-removal` also gain B-52's scenarios for `done`, `rm` and
  `restore`: repeated IDs, ID `0`, mixed states, the boundaries.

## Impact

- Backlog: completes B-16, B-15, B-49, B-62 and B-52.
  - B-62 joins from row 15, tidy-structure-and-tests, which keeps B-40, B-48 and B-77.
  - B-52 joins from row 17, close-spec-gaps, by the user's choice at G1, since its trigger
    fired; close-spec-gaps keeps B-69.
- Decisions:
  - At G1 the user chose a plain delete for purge (the architect's F-01, option a): an
    erased title can stay readable in the file until SQLite reuses the space (RK-11,
    accepted).
  - ADR-07 says that purge is "deliberately not built". A new ADR-24 supersedes
  it: it keeps ADR-07's IDs that are never reused and its `rm` without confirmation, and adds
  purge, which erases rows after a question or `--yes`. The draft comes from
  `/architect decide`. At archive, ADR-08's Consequences line "There is no command to
  reopen a done task (B-16)" is replaced: `undo` clears only the completion time, so
  ADR-08's independent timestamps hold. No other accepted ADR is contradicted. ADR-04's
  layers are kept: the new domain module imports only from the domain.
- Code:
  - `domain`: `state_rules.py` (new), `errors.py` (`TaskNotInBinError`);
  - `storage`: `transitions.py`, `task_changes.py`;
  - `service`: `tasks.py`, `new_task.py` (new);
  - `cli`: `__init__.py`, `parsers.py`, `changes.py`, `capture.py` (one import), `purge.py`
    (new);
  - `render.py` (`format_undone`).
- Tests:
  - the features and steps of task-completion, task-removal and program-help;
  - a terminal-like standard input for the behavior tests;
  - unit tests for the domain checks, the storage transitions, the service and the CLI
    texts;
  - `test_service.py` and `test_new_task.py` moved to the two-step add;
  - end-to-end tests for `undo`, `purge --yes` and a refused purge with no terminal.
- Docs: `README.md` (commands, package tree), ADR-24 with the index, the ADR-08
  consequence.
- Data: no schema change. Purge deletes rows. `AUTOINCREMENT` keeps every ID used once,
  including the highest one.

## Assumptions

- The answer is read as one line. Surrounding whitespace and letter case are ignored, so
  `y`, `Y`, `yes` and ` Yes ` erase.
- The list before the question is the `list --bin` table, removal time included. With
  `--yes` no table is shown, only the `erased` lines.
- The question and the table go to standard output, as `add`'s `Title:` prompt does.
  "Nothing erased." is an error on standard error (`tq: Nothing erased.`).
- `--all` erases the tasks it showed, not tasks that were added to the bin while the
  question waited.
- `undo` keeps a task's original creation time. Only the completion time is cleared.
