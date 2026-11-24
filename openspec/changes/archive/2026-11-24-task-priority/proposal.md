# Proposal

## Why

Tasks differ in how much they matter, and the person adding a task knows it at that moment. Setting a priority should cost one short option, not a second command, so that it actually gets used. Priority is also the data that ordered lists and later notification behavior will depend on.

## What Changes

- `tq add` gains `-p` / `--priority`, taking one value: a name (`high`, `medium`, `low`), a one-letter alias (`h`, `m`, `l`), or a number (`1`, `2`, `3`, where 1 is the most urgent). Matching is case-insensitive.
- Without the option, a task has medium priority.
- An invalid priority is rejected with an error listing the accepted values, and nothing is written.
- The confirmation line shows the priority when it is not medium, for example `added #5  call dentist  [high]  (due today 14:35)`.
- Stored priority uses 1 = high, 2 = medium, 3 = low, so ascending order is most-urgent-first for future ordered views.
- Existing databases are upgraded in place when first opened: older tasks keep working and become medium priority.

Assumptions made here, open to correction: three levels are enough; priority is a label and an ordering key only for now, and it does not change notification behavior; the repeated-flag form (`-pp`) and inline markers such as `!` or `#1` are not supported, because `!` and `#` are interpreted by the shell.

Out of scope: listing or sorting tasks (there is no list command yet), changing the priority of an existing task, and notification behavior based on priority.

Depends on: `add-task-command` being applied and archived, so that the `task-capture` capability and the `tasks` table exist.

## Capabilities

### New Capabilities
- `task-priority`: Setting, validating, displaying and durably storing a task's priority when it is created, including the in-place upgrade of existing task data.

### Modified Capabilities
<!-- None: the new option is covered by the new capability and no existing requirement changes. -->

## Impact

- `domain/task.py`: `Task` gains a `priority` field; a new `domain/priority.py` holds the `Priority` values and the text-to-priority function.
- `storage/task_store.py`: new `priority` column, schema version 2, and a small migration from version 1.
- `service.py` and `cli.py`: pass the priority through and extend the confirmation line.
- No new dependencies.
