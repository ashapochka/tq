# Tasks

Backlog items: every group serves B-119.

The test engineer writes the tests. No software-engineer run is planned, because the code
already behaves as the deltas say (design D1). The Lead writes the specs and records and
runs the mutations of D3. The three test groups touch disjoint feature files and step
modules, so they run in parallel. Only group 3 may edit `tests/support/steps_common.py`;
groups 1 and 2 add a missing step to their own step module. Every `Run:` line uses
`-q --tb=line -rf`.

## 1. Due values, add, when and list

- [x] 1.1 Tests (test engineer), as D2 and D3 say:
  - due-expressions: "Past date without a time of day" (new); "Impossible calendar value"
    checks `tq: '2026-13-45 25:99' is not a real date and time.`, the accepted forms and
    status 1; "Free-text due time", "Bare hour rejected" and the three ambiguous-date
    scenarios check status 1; Gherkin comments name the requirements' new names ("A due
    expression in no accepted form is refused"; "Impossible calendar value" under "A date
    or time outside the calendar or the clock lists the accepted forms");
  - due-preview: "Preview of an invalid expression" checks status 1;
  - task-capture: the three empty-title scenarios and "Due words before the title without
    a separator" check status 1;
  - task-list: the two usage-error scenarios of "List accepts only a view option" check
    status 2.
  - Tests: `tests/features/due_expressions.feature`, `tests/features/due_preview.feature`,
    `tests/features/task_capture.feature`, `tests/features/task_list.feature`, and the
    step modules `tests/support/steps_due.py`, `tests/support/steps_capture.py`,
    `tests/support/steps_command_line.py`, `tests/support/steps_list.py`.
  - Reuse: the steps of `tests/support/steps_common.py` (read only for this group),
    `steps_due.py`, `steps_capture.py`, `steps_command_line.py`, `steps_list.py`.
  - Design: D1, D2, D3, "Test strategy".
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/features/test_due_expressions.py tests/features/test_task_capture.py tests/features/test_task_list.py -q --tb=line -rf`.

## 2. Unknown IDs and the bin: done, undo, rm, restore, purge

- [x] 2.1 Tests (test engineer), as D2 and D3 say:
  - task-completion: "Several unknown IDs refused by done", "Unknown ID refused by done
    before a task in the bin", "Several unknown IDs refused by undo", "Unknown ID refused
    by undo before a task in the bin" (new); every scenario of the unknown-ID, bin and
    1000-ID requirements for `done` and `undo` checks status 1;
  - task-removal: "Several unknown IDs refused by rm", "Several unknown IDs refused by
    restore", "Unknown ID refused by rm beside a task already in the bin" (new); every
    scenario of the unknown-ID and 1000-ID requirements checks
    status 1;
  - task-purge: "Several unknown IDs refused by purge", "Unknown ID refused by purge before
    a task not in the bin" (new); every scenario of the not-in-bin, unknown-ID and 1000-ID
    requirements checks status 1.
  - Tests: `tests/features/task_completion.feature`, `tests/features/task_removal.feature`,
    `tests/features/task_purge.feature`, and the step modules
    `tests/support/steps_lifecycle.py`, `tests/support/steps_purge.py`.
  - Reuse: the steps of `tests/support/steps_common.py` (read only for this group),
    `steps_lifecycle.py`, `steps_purge.py`, `steps_list.py` (read only),
    `steps_command_line.py` (read only).
  - Design: D1, D2, D3, "Test strategy".
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/features/test_task_completion.py tests/features/test_task_removal.py tests/features/test_task_purge.py -q --tb=line -rf`.

## 3. The data location and the watch's closed pipe

- [x] 3.1 Tests (test engineer), as D2 and D3 say:
  - task-storage: "Listing on the first run creates the data location", "Due preview and
    help create no data location" and "A mistake typed to add on the first run creates no
    data location" (new); Gherkin comments name "A stored task
    survives interrupts and crashes" and "Which commands create the data location" ("First
    run" moves under it);
  - failure-reporting and task-reminders: "Reader of watch output goes away" moves from
    `failure_reporting.feature` to `task_reminders.feature` with its steps unchanged;
  - a step "exits with a non-zero status" that no scenario uses any more after groups 1
    and 2 is deleted at the end of group 3 (the Lead says which, after groups 1 and 2).
  - Tests: `tests/features/task_storage.feature`, `tests/features/failure_reporting.feature`,
    `tests/features/task_reminders.feature`, and the step modules
    `tests/support/steps_failures.py`, `tests/support/steps_reminders.py`,
    `tests/support/steps_common.py`.
  - Reuse: the data-location steps of `steps_common.py`, `steps_failures.py` and
    `steps_reminders.py` ("the data location does not exist yet", "the data location
    still does not exist").
  - Design: D2, D3, "Test strategy".
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each new one is red under its D3
    mutation.
  - Run: `uv run pytest tests/features/test_task_storage.py tests/features/test_failure_reporting.py tests/features/test_task_reminders.py -q --tb=line -rf`.

## 4. Green and integration (Lead)

- [x] 4.1 Green: no code; the D3 mutations, each restored; the gate command passes.
- [x] 4.2 At archive: the Purposes of task-show (F-08) and task-storage (spec review F-05),
  as D2 says.
- [x] 4.3 Code review: the `code-reviewer` on the change's diff, and its triaged findings.
- [x] 4.4 `/architect review close-spec-review-findings` only if the `verify` task prints
  a TRIGGER.
- [x] 4.5 `/qa close-spec-review-findings`, with an exact report of its results.
- [x] 4.6 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.

## 5. Review fixes (VERIFY, first round)

- [x] 5.1 Spec and docs (Lead): the scenario "Unknown ID refused by done beside a task
  already done" in task-completion (the code reviewer's note: only `rm` checked standard
  output); the scenario counts in the proposal and design (code review F-04).
- [x] 5.2 Tests (test engineer), as design "Review fixes" says: code review F-01 (the
  prompt step checks the whole standard error), F-02 (the 1000-ID step checks one `tq: `
  line), F-03 ("Impossible calendar value" beside its requirement's other scenarios, the
  duplicated comment deleted), and the new scenario.
  - Tests: `tests/support/steps_command_line.py`, `tests/support/steps_lifecycle.py`,
    `tests/features/due_expressions.feature`, `tests/features/task_capture.feature`,
    `tests/features/task_completion.feature`.
  - Red: none (`--passing`); each is red under its mutation in design "Review fixes".
  - Run: `uv run pytest tests/features/test_task_capture.py tests/features/test_task_completion.py tests/features/test_task_removal.py tests/features/test_task_purge.py tests/features/test_due_expressions.py -q --tb=line -rf`.
- [x] 5.3 The `fixes` task (gates, the QA pack, the diff since the review's snapshot) and
  the code reviewer's rerun on that diff.
- [x] 5.4 Second round (test engineer): the rerun's F-01, task-show's 1000-ID step
  (`tests/support/steps_by_id.py`) checks one `tq: ` line and the literal 1000, proved by
  the line-break mutation of design "Review fixes"; the gate command passes.
