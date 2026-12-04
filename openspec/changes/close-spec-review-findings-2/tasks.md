# Tasks

Backlog items: every group serves B-131.

The test engineer writes the tests. No software-engineer run is planned, because the code
already behaves as the deltas say (design D1). The Lead runs the mutations of D3 and makes
the archive edits. The three test groups touch disjoint feature files and step modules, so
they run in parallel. Only group 1 may edit the shared step modules
`tests/support/steps_common.py` and `tests/support/steps_command_line.py`; groups 2 and 3
add a missing step to their own step module and read the shared ones only. Every `Run:` line
uses `-q --tb=line -rf`. The five scenario renames of design D2 are not in these groups:
the Lead makes them at archive.

## 1. Due expressions and add

- [x] 1.1 Tests (test engineer), as D2 and D3 say:
  - task-capture: "Due option without a value refused by add" (new: each of `tq add call --due`,
    `tq add call --due -p high` and `tq add --due -- call`, a usage error, status 2, `tq list` prints `No tasks.`);
  - due-expressions: "Today at exactly the default time" (local time 09:00, the message
    and hint of "Today with the default time already passed", status 1) and "Midnight as a
    word" (local time 08:00, due time tomorrow at 00:00).
  - Tests: `tests/features/task_capture.feature`, `tests/features/due_expressions.feature`,
    and the step modules `tests/support/steps_due.py`,
    `tests/support/steps_command_line.py`, `tests/support/steps_common.py`.
  - Reuse: the steps of `steps_common.py` ("the local time is 09:00"), `steps_due.py`,
    `steps_capture.py` (read only), `steps_command_line.py`.
  - Design: D1, D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/features/test_task_capture.py tests/features/test_due_expressions.py -q --tb=line -rf`.

## 2. Failure reporting, the wait for a writer and the interrupted add

- [x] 2.1 Tests (test engineer), as D2 and D3 say:
  - failure-reporting: "Reader of dup output goes away" and "Reader of reschedule output
    goes away" (new; extend the step regexes of `_when_ids_reader_gone` in
    `steps_failures.py` for `tq dup 1` and `tq 1 --due +1h`, with the local clock steps
    for the second);
  - task-storage: "Database busy for a moment" (new; behavior with the shortened timeout
    of `write_lock.py` and a lock released by a timer well inside it; plus one
    end-to-end test beside `test_a_lock_held_past_the_real_timeout`, real 5 s timeout,
    lock held for about one second) and "Command interrupted during add" (changed: the
    concrete GIVEN, WHEN and THENs of the delta, with the interrupt kept as design D2
    says, "What interrupted means"; the old steps that no scenario uses any more are
    deleted).
  - Tests: `tests/features/failure_reporting.feature`, `tests/features/task_storage.feature`,
    and the step modules `tests/support/steps_failures.py`, `tests/support/steps_capture.py`,
    and `tests/e2e/test_failures_e2e.py`.
  - Reuse: `write_lock.py` (`take_write_lock`), `crash_writer.py`
    (`kill_writer_mid_transaction`), `steps_common.py` and `steps_command_line.py` (read
    only), the HOLD_LOCK helper of `tests/e2e/test_failures_e2e.py`.
  - Design: D1, D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each new one is red under its D3
    mutation. "Command interrupted during add": red under the test-side mutation of design D3 (the database file damaged after the kill).
  - Run: `uv run pytest tests/features/test_failure_reporting.py tests/features/test_task_storage.py tests/e2e/test_failures_e2e.py -q --tb=line -rf`.

## 3. Task ID form, reminders and rescheduling

- [x] 3.1 Tests (test engineer), as D2 and D3 say:
  - task-show: "ID 0 is an unknown ID for the ID form" (`tq 0`, `tq: There is no task #0.`,
    status 1) and "An ID with leading zeros is named without them by the ID form" (`tq 007`,
    `tq: There is no task #7.`, status 1);
  - task-reminders: "Reminded at exactly its due time" (a `tq watch --once` at 09:00 for a
    task due at 09:00 prints `due #1  call mom  (Tue 24 Nov 09:00)`);
  - task-rescheduling: "Task in the bin refused by reschedule before a done task" (#1 in
    the bin, #2 done, `tq 2 1 --due +1h`, `tq: Task #1 is in the bin; restore it first
    with: tq restore 1`, status 1, nothing changed) and "Unknown ID refused by reschedule
    before a task in the bin" (#1 in the bin, `tq 1 7 --due +1h`, `tq: There is no task
    #7.`, status 1, `tq list --bin` still shows #1);
  - task-show also: "A very long unknown ID refused by the ID form" (`tq
    99999999999999999999`) and "An ID with leading zeros is named without them by the ID
    form with --due" (`tq 007 --due +1h`, `tq: There is no task #7.`, status 1).
  - Tests: `tests/features/task_show.feature`, `tests/features/task_reminders.feature`,
    `tests/features/task_rescheduling.feature`, and the step modules
    `tests/support/steps_by_id.py`, `tests/support/steps_reminders.py`.
  - Reuse: `steps_common.py` and `steps_command_line.py` (read only), `steps_by_id.py`,
    `steps_reminders.py`, `steps_lifecycle.py` (read only).
  - Design: D1, D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/features/test_task_show.py tests/features/test_task_reminders.py tests/features/test_task_rescheduling.py -q --tb=line -rf`.

## 4. Archive edits, mutations and gates (Lead)

- [x] 4.1 Remove the folders `specs/due-preview/` and `specs/program-help/` of this change
  (design D2): they hold a note and no delta, and `openspec validate --strict` refuses them.
- [x] 4.2 The D3 mutations, each restored; list the result of each.
- [ ] 4.3 At CLOSE, right after the archive and before its commit: the Lead renames the
  five scenarios of design D2 in the main specs and sets the Purpose of failure-reporting
  (F-01): "(an `add` whose output is cut off still asks for the title and stores the
  task)", and adds to task-storage's Purpose "and that a changing command waits up to five
  seconds for another program's write lock" (spec review F-05); one test-engineer run renames the same five Gherkin scenarios in
  `tests/features/task_capture.feature`, `failure_reporting.feature`,
  `due_preview.feature` and `program_help.feature`, steps unchanged (the feature files are
  its lane); then the gate command passes, `check_traceability.py` included.
- [ ] 4.4 Code review of the diff, and its triaged findings.
- [ ] 4.5 `/qa close-spec-review-findings-2`, with an exact report of its results.
- [ ] 4.6 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.
