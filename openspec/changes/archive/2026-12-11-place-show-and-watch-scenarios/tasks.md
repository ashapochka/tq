# Tasks

Backlog items: B-194 is served by the delta spec alone; group 1 serves B-195.

There is no code group: the behavior exists. Every `Run:` line uses `-q --tb=line -rf`.

## 1. The running-watch scenario

- [x] 1.1 Tests (test engineer): add the Gherkin scenario "Reader of a running watch goes
  away" under the comment line of the requirement "A watch cut off by a closed pipe has counted
  its reminders", with steps for a running `tq watch` whose reader closes the pipe after the
  first reminder line, times from the injected clock, no real waiting. It passes on the current
  code by design: a boundary guard (the red check names it with `--passing`). If the in-process
  harness cannot close the pipe after the first line of a running watch, say so and stop: the
  Lead decides. Add also "Reader goes away from a check of two tasks" (the spec review's F-01:
  two tasks due in one `tq watch --once` check whose reader is already gone; both count as
  reminded, probed on 2026-12-11), reusing the steps of "Reader of watch output goes away"; it
  passes today too. No test change for task-show.
  - Tests: `tests/product/features/task_reminders.feature`.
  - Reuse: `tests/product/features/test_task_reminders.py` and `tests/support/steps_reminders.py`
    (the `_run_into_pipe` helper, about line 223, and the `tq watch ... for N seconds` step,
    about line 296); the steps of "Reader of watch output goes away".
  - Design: D2, D3.
  - Run: `uv run pytest tests/product/features/test_task_reminders.py tests/product/features/test_task_show.py -q --tb=line -rf`.

