# Proposal

## Why

A review of the four specs with the `spec-reviewer` agent (all findings checked against the spec text, feature files and code) found places where the written contract is weaker than the code and the tests:

- `+0m` is refused with "must be in the future", but the offset requirement says `<n>` must be a positive integer, so the unrecognized-format requirement would call for a different error.
- Three scenarios (`task-list`: "Future due time not marked", "Task without a due time never overdue"; `task-priority`: "Medium priority not shown") only say something is absent. They pass when the command prints nothing at all, the same defect that bit us before.
- "Upgrade interrupted" has no command a user runs and no observable result.
- Several `task-list` scenarios state dates ("Wed 25 Nov") that are only right if today is 24 November 2026, which the Gherkin Background sets but the spec never says.

The behavior already works. This change makes the contract say what the code does and gives each scenario a way to fail.

## What Changes

- `task-capture`: reword the relative-offset requirement so a zero offset is a recognized form that is refused like any time that is not in the future. No scenario changes.
- `task-list`: add a positive expected line to the two vacuous scenarios, and a `GIVEN` fixing the local date in every scenario whose expected text contains a date.
- `task-priority`: say the priority is shown in square brackets; give "Medium priority not shown" a positive outcome; rewrite "Upgrade interrupted" around commands a user runs.
- Update the matching Gherkin scenarios and steps so spec and tests agree. No change to `src/`.
- Out of scope: new behavior, new scenarios (see `cover-untested-contract`), splitting `task-capture` (a later change), renaming the confirmation requirement (also in `cover-untested-contract`, which edits that requirement).

## Capabilities

### New Capabilities
<!-- None. -->

### Modified Capabilities
- `task-capture`: "Schedule a task with a relative offset" is reworded; scenarios unchanged.
- `task-list`: "List the stored tasks", "Show due times in local time" and "Mark overdue tasks" gain a fixed date and positive outcomes; no scenario is added, removed or renamed.
- `task-priority`: "Confirmation shows a non-default priority" and "Existing data survives the upgrade" are reworded; no scenario is added, removed or renamed.

## Impact

- Specs: the three capabilities above (delta files in this change).
- Tests: `tests/features/task_list.feature`, `tests/features/task_priority.feature`, and step modules under `tests/support/`.
- No product code, no dependencies, no database change.
