# Proposal

## Why

The same spec review found four promises in the contract that no scenario exercises, although the code already keeps them:

- `task-capture` says due times are stored so they "do not change meaning if the local time zone changes", but every time-zone scenario adds and lists in one zone, so a program that stored the wall-clock time would pass.
- The year rule ("year only when it is not the current year") is stated in `task-list`, as being what the `add` confirmation does, but no scenario checks the confirmation or `tq when` for a later year.
- `task-capture` says data stays on the Linux filesystem, but no scenario shows the actual behavior: `tq` refuses a data location under `/mnt`, with an error, a non-zero exit and nothing created.
- The confirmation requirement is titled "interpreted due **date**" although it, and every other spec, means the due **time**.

## What Changes

- `task-capture`: add a scenario that a due time keeps its meaning when the time zone changes; add a confirmation scenario for a later year and put the year rule in that requirement; replace the vague "Linux filesystem" wording with the observable refusal and a scenario for it; rename the confirmation requirement to say "due time".
- `due-preview`: add the year rule to the preview requirement and a scenario for a later year.
- Add the matching Gherkin scenarios and one new step (change the time zone mid-scenario).
- No change to `src/`: the behavior exists. Out of scope: wording changes to existing scenarios (that is `tighten-spec-contract`), splitting `task-capture` (a later change), terminology beyond this one heading.

## Capabilities

### New Capabilities
<!-- None. -->

### Modified Capabilities
- `task-capture`: "Display times in local time" (one scenario added), "Durable and atomic storage" (reworded, one scenario added), "Confirmation names the interpreted due date" (renamed "...due time", year rule added, one scenario added).
- `due-preview`: "Preview a due expression" (year rule added, one scenario added).

## Impact

- Specs: `task-capture` and `due-preview` (delta files in this change).
- Tests: `tests/features/task_capture.feature`, `tests/features/due_preview.feature`, and a step in `tests/support/`.
- No product code, no dependencies, no database change. Four scenarios are added (three in `task-capture`, one in `due-preview`).
