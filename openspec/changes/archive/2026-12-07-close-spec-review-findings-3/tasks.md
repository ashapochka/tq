# Tasks

Backlog items: every group serves B-154.

The test engineer writes the tests. No software-engineer run is planned, because the code
already behaves as the deltas say (design D1). The Lead runs the mutations of D3 and makes
the archive edits. The three test groups touch disjoint feature files and step modules, so
they run in parallel. Only group 1 may edit the shared step modules
`tests/support/steps_common.py` and `tests/support/steps_command_line.py`; groups 2 and 3
add a missing step to their own step module and read the shared ones only. Every `Run:` line
uses `-q --tb=line -rf`. The Purpose edits of design D2 are not in these groups: the Lead
makes them at archive.

## 1. Add and help

- [x] 1.1 Tests (test engineer), as D2 and D3 say:
  - program-help: "Help words after the separator of add are a title" (new: `tq add -- -h`,
    then `tq add -- --help`, the lines `added #1  -h` and `added #2  --help`, each status 0,
    `tq list` shows both);
  - task-capture: "Title words on both sides of the due expression" (new: `tq add call
    --due fri 5pm dentist`, no task, the error lists the accepted forms and ends with `Only 'fri 5pm' reads as a due
    time. If the rest is your title, put the title first, or write -- after the due time.`,
    status 1), "Data location that cannot be entered refused before the title prompt" (new:
    the `Cannot open the data location` line, no `Title:` prompt, no task, status 1) and
    "Database that is not a task database reported after the title prompt" (new: `tq add`
    with no title words and the answer `call`, `Title: ` printed, then the
    not-a-task-database line, status 1, the file unchanged); and "Windows mount refused
    before the title prompt" (changed: its last step says "exits with status 1"; the check
    becomes exactly 1); and "Due words before the title without a separator" (changed: the
    error lists the accepted forms and ends with `Only 'tomorrow 9am' reads as a due time.
    If the rest is your title, put the title first, or write -- after the due time.`, then
    status 1). The scenario "Data location that cannot be entered refused before the title
    prompt" has a GIVEN of two steps, worded as failure-reporting's "Data location that
    cannot be opened reported": reuse its steps.
  - Tests: `tests/product/features/program_help.feature`,
    `tests/product/features/task_capture.feature`, and the step modules
    `tests/support/steps_capture.py`, `tests/support/steps_command_line.py`,
    `tests/support/steps_common.py`.
  - Reuse: the steps of `steps_common.py` and `steps_command_line.py`; `steps_failures.py`
    (read only: its steps for a data location with no permission and for a file that is
    not a database, as "Data location that cannot be opened reported" and "File is not a
    task database" use them; a missing step goes into `steps_capture.py`).
  - Design: D1, D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int` (read the real signature in
    `src/tq/cli/__init__.py`).
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/product/features/test_program_help.py tests/product/features/test_task_capture.py -q --tb=line -rf`.

## 2. Task ID form and time of day

- [x] 2.1 Tests (test engineer), as D2 and D3 say:
  - task-show: "Several unknown IDs refused by the ID form" (new: `tq 8 7 8`, standard
    error is the line `tq: There is no task #8. There is no task #7.`, status 1),
    "Several unknown IDs refused by the ID form with --due" (new: `tq 8 7 8 --due +1h`, the
    same line, status 1) and
    "Repeated IDs count towards the limit for the ID form" (new: `tq add call`, then `tq`
    with the ID 1 given 1001 times, `tq: At most 1000 task IDs can be given at once; 1001
    were given.`, status 1);
  - due-expressions: "Time of day equal to now" (new: local time 09:00, `tq add stand-up
    --due 09:00`, a task due tomorrow at 09:00).
  - Tests: `tests/product/features/task_show.feature`,
    `tests/product/features/due_expressions.feature`, and the step modules
    `tests/support/steps_by_id.py`, `tests/support/steps_due.py`.
  - Reuse: `steps_common.py` and `steps_command_line.py` (read only), `steps_by_id.py`
    (the steps of "More than 1000 IDs refused by the ID form"), `steps_due.py` (the steps
    of "Time of day already passed today").
  - Design: D1, D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/product/features/test_task_show.py tests/product/features/test_due_expressions.py -q --tb=line -rf`.

## 3. Reminders, storage and failure status

- [x] 3.1 Tests (test engineer), as D2 and D3 say:
  - task-reminders: "A task whose due time was removed is not reminded" (new: at 08:00
    `tq add call mom --due 09:00`; at 10:00 `tq 1 --due none`; `tq watch --once` prints
    nothing and exits 0; `tq list` prints `#1  -  -  call mom`);
  - task-storage: "Plain watch creates the task database" (new: the data location does not
    exist, `tq watch` for 1 minute and then Ctrl-C, status 0, the task database exists);
  - failure-reporting: the two requirements "Storage failures are reported in one line" and
    "A data location under /mnt is refused" (changed: every step that says "exits with a
    non-zero status" now says "exits with status 1"; the check becomes exactly 1).
  - Tests: `tests/product/features/task_reminders.feature`,
    `tests/product/features/task_storage.feature`,
    `tests/product/features/failure_reporting.feature`, and the step modules
    `tests/support/steps_reminders.py`, `tests/support/steps_failures.py`.
  - Reuse: `steps_common.py` and `steps_command_line.py` (read only), `steps_reminders.py`
    (the clock steps and the `watch` for a time and Ctrl-C step), `steps_failures.py`,
    `steps_lifecycle.py` (read only).
  - Design: D1, D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each is red under its D3 mutation (the
    status of failure-reporting under `EXIT_REFUSED = 2`).
  - Run: `uv run pytest tests/product/features/test_task_reminders.py tests/product/features/test_task_storage.py tests/product/features/test_failure_reporting.py -q --tb=line -rf`.

## 4. Archive edits, mutations and gates (Lead)

- [x] 4.1 The D3 mutations, each restored; list the result of each.
- [x] 4.2 At CLOSE, right after the archive and before its commit: the Lead sets due-preview's
  Purpose ("a due expression", F-10) and failure-reporting's Purpose ("exit status 1" in
  place of "a non-zero exit status", F-02); then the gate command passes,
  `check_traceability.py` included.
- [x] 4.3 Code review of the diff, and its triaged findings.
- [x] 4.4 `/qa close-spec-review-findings-3`, with an exact report of its results.
- [x] 4.5 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.
