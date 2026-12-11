# Proposal

## Why

The spec review of 2026-12-10 found two scenarios that are not placed where their requirement
speaks. task-show's "Show tasks by ID" holds the scenario "Unknown ID refused by the ID form",
but its text says nothing about unknown IDs: another requirement owns that message (B-194).
task-reminders' "A watch cut off by a closed pipe has counted its reminders" covers `watch`,
but its one scenario runs `tq watch --once`; a running `tq watch` whose reader goes away has
no scenario, and the text says "nothing written to standard error", which a running watch's
start line contradicts (B-195). Behavior does not change: the spec catches up with it.

## What Changes

- **task-show:** "Show tasks by ID" gains a clause: an ID naming no task is refused as "An
  unknown ID in the task ID form is named without leading zeros" says. Other wording is
  shortened to keep the text under 500 characters, with the same meaning. All six scenarios
  are unchanged.
- **task-reminders:** "A watch cut off by a closed pipe has counted its reminders" says that
  nothing is written to standard error but the start line a running `watch` printed when it
  started (`watch --once` prints none), and that a running `watch` finds the reader gone
  only when it next writes, so it ends at its next reminder. The scenario "Reader of watch
  output goes away" is unchanged; "Reader goes away from a check of two tasks" and "Reader of
  a running watch goes away" are new and state today's behavior (probed 2026-12-11).
- Code: none.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `task-show`: "Show tasks by ID", one clause added, no scenario changed.
- `task-reminders`: "A watch cut off by a closed pipe has counted its reminders", reworded,
  with two new scenarios.

## Impact

- Code: none.
- Specs and tests: the two delta specs; Gherkin in
  `tests/product/features/task_reminders.feature` (two new scenarios), steps in
  `tests/product/features/test_task_reminders.py` and `tests/support/steps_reminders.py`.
  No test change for task-show.
- Docs: none. Decisions: no new ADR.
- Backlog: `Backlog: B-194, B-195`.
- Kind: other.
- Risks: see the design ("Risks").
