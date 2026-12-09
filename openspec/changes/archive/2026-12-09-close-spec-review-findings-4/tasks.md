# Tasks

Backlog items: every group serves B-169.

The test engineer writes the tests. No software-engineer run is planned, because the code
already behaves as the deltas say (design D1). The Lead runs the mutations of D3 and makes
the archive edits. The two test groups touch disjoint feature files and step modules, so
they run in parallel. Only group 1 may edit the shared step modules
`tests/support/steps_common.py` and `tests/support/steps_command_line.py`; group 2 adds a
missing step to `tests/support/steps_purge.py` and reads the others only. Every `Run:` line
uses `-q --tb=line -rf`.

## 1. Task ID form, dup and rescheduling

- [x] 1.1 Tests (test engineer), as D2 and D3 say:
  - task-show: "Shown tasks' titles line up" (new: `tq 1 2 3` with a done-and-in-the-bin
    task, an active task with a due time and one without; every title in the same column, no
    line ends with a space, status 0), "A task in the bin past its due time is not shown
    overdue" (new: at 08:00 `tq add stand-up --due today 09:00`, `tq rm 1`, at 10:00 `tq 1`
    prints `#1  -  Tue 24 Nov 09:00 (in the bin)  stand-up`; reuse the steps of "A done task
    past its due time is not shown overdue"), "An ID of thousands of digits is an unknown ID
    for the ID form" and "... for the ID form with --due" (new: the ID of 4400 digits, with and
    without `--due +1h`; `tq: There is no task #` and the digits and `.`, status 1, `tq list`
    unchanged);
  - task-duplication: "ID 0 is an unknown ID for dup", "An ID with leading zeros is named
    without them by dup", "A very long ID is an unknown ID for dup" and "An ID of thousands
    of digits is an unknown ID for dup" (new, status 1, no task added), "Dup to a due time
    followed by other words" (new: `tq dup 1 --due fri 5pm call`, the accepted forms and
    `Only 'fri 5pm' reads as a due time.` at the end, status 1, no task added), "A repeated
    due option keeps the last value in dup" (new: `tq dup 1 --due blah --due +1h`, a copy due
    an hour from now, status 0) and "The example of a time names the ID as a number in dup"
    (new: at 10:00 `tq dup "#01" --due today`, the line ending `tq dup 1 --due today 17:00.`,
    status 1, no task added);
  - task-rescheduling: "Reschedule to a due time followed by other words" (new: `tq 1 --due
    fri 5pm call`, the error ending `Only 'fri 5pm' reads as a due time.`, status 1, the due
    time unchanged) and "Reschedule to a day whose default time has passed" (changed: its
    command is `tq "#2" 02 01 --due today` and its error line ends `tq 2 2 1 --due today
    17:00.`).
  - Tests: `tests/product/features/task_show.feature`,
    `tests/product/features/task_duplication.feature`,
    `tests/product/features/task_rescheduling.feature`, and the step modules
    `tests/support/steps_by_id.py`, `tests/support/steps_common.py`,
    `tests/support/steps_command_line.py`.
  - Reuse: the steps of `steps_common.py`, `steps_command_line.py` (the 4400-digit WHEN at
    line 192 takes `done|undo|rm|restore|purge`: extend it for `tq dup`, bare `tq` and `tq`
    followed by `--due +1h`, and find the THEN that checks `followed by those 4400 digits`),
    `steps_by_id.py` (`tq list` prints exactly the line, the repeated-ID steps),
    `steps_list.py` (read only: "every title starts in the same column" and "no line ends
    with a space" read `world.stdout`: check that they serve `tq 1 2 3`, and move them to a
    shared module if they do not), `steps_due.py` (read only: "an error that ends with",
    "listing the accepted forms"); a missing step goes into `steps_by_id.py`.
  - Design: D1, D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int` (read the real signature in
    `src/tq/cli/__init__.py`).
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/product/features/test_task_show.py tests/product/features/test_task_duplication.py tests/product/features/test_task_rescheduling.py -q --tb=line -rf`.

## 2. Purge

- [x] 2.1 Tests (test engineer), as D2 and D3 say:
  - task-purge: "No ID given to purge" and "IDs and all together refused by purge" (changed:
    the usage error is the whole line `tq purge: error: give task IDs, or --all for every
    task in the bin` and `tq purge: error: give task IDs or --all, not both`), "Purge refuses
    an unknown ID while another program writes" (new: `tq purge --yes 7`, `tq: There is no
    task #7.`, status 1 before the lock is released), "Purge refuses a task not in the bin
    while another program writes" (new: `tq purge --yes 1` with #1 active, the not-in-the-bin
    line, status 1 before the lock is released) and "Purge of an empty bin while another
    program writes" (new: `tq purge --all`, `Nothing in the bin.` on standard output, status
    0 before the lock is released).
  - Tests: `tests/product/features/task_purge.feature`, and the step module
    `tests/support/steps_purge.py`.
  - Reuse: `steps_failures.py` (read only: the GIVEN "another program holds a write lock on
    the task database and keeps it for longer than five seconds" and its lock fixture),
    `tests/support/write_lock.py` (read only), `steps_list.py` (read only: the WHEN "the user
    runs `...` while the lock is still held" and "exits with status N before the lock is
    released"), `steps_command_line.py` (read only: "the command prints the usage error"). A
    missing step, for the standard-output line of the empty bin, goes into `steps_purge.py`.
  - Design: D1, D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/product/features/test_task_purge.py -q --tb=line -rf`.

## 3. Mutations, review and gates (Lead)

- [x] 3.1 The D3 mutations, each restored; list the result of each.
- [x] 3.2 Code review of the diff, and its triaged findings.
- [x] 3.3 `/qa close-spec-review-findings-4`, with an exact report of its results.
- [x] 3.4 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.
- [x] 3.5 At CLOSE, right after the archive and before its commit: the Lead extends
  task-show's Purpose (the change's spec review, F-04) to "..., its limit of 1000 IDs and
  its unknown-ID error, with or without `--due` (rescheduling is task-rescheduling),
  showing tasks without waiting for a writer, and the hint when a command name follows the
  IDs."; then the gate command passes, `check_traceability.py` included.
