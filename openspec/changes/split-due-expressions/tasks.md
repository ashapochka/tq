# Tasks

Backlog items: every group serves B-01.

## 1. The Gherkin follows its requirements (test engineer)

- [x] 1.1 Tests, as D2 says: the feature rename and binders, the moved scenarios, the
  text fixes of D1, the new overlap scenario.
  - Tests: `tests/features/task_capture.feature`, `tests/features/due_expressions.feature`
    (from `task_capture_flexible_due.feature`), `tests/features/test_due_expressions.py`
    (from `test_task_capture_flexible_due.py`), `tests/features/task_storage.feature`
    (new), `tests/features/test_task_storage.py` (new), `tests/features/task_list.feature`,
    `tests/features/due_preview.feature`, `tests/features/failure_reporting.feature`,
    `tests/features/task_duplication.feature`, `tests/features/task_rescheduling.feature`
    (the "accepted forms" wording), and the step modules `tests/support/steps_due.py`,
    `steps_capture.py` or `steps_common.py` only for wording no step has yet.
  - Reuse: every existing step; the binder pattern of `tests/features/test_task_list.py`.
  - Design: D1, D2.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none expected (the behavior holds); the overlap scenario is red only under D2's
    mutation; a step that does not match the new wording fails as "step not found" until
    written.
  - Run: `uv run pytest tests/features -q --tb=line -rf`.
- [x] 1.2 Green (Lead): no code; the gate command passes.

## 2. Integration (Lead)

- [ ] 2.1 At archive: the Purposes. due-expressions: "Says how `tq` reads a due
  expression, the words after `--due` and after `tq when`: its forms, its refusals, the
  daylight-saving changes, and how a due time is written." task-storage: "Says where `tq`
  keeps the tasks and that a stored task survives an interrupt or a crash." task-capture:
  "Lets a user add a task from the command line with `tq add`: its title, a due expression
  (due-expressions) and a priority (task-priority), and the confirmation line."
- [x] 2.2 Spec review of the deltas (`/spec-review split-due-expressions`), before the
  tests.
- [x] 2.3 Code review of the test diff; prompt audit of L-54 and its change-lifecycle line
  (written after polish-task-id-form's audits).
- [x] 2.4 `/qa split-due-expressions` (gaps: none new in behavior; the due area's scripted
  pass).
- [x] 2.5 Gate: `uv run python scripts/run_gates.py`.
