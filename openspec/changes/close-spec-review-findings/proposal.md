# Proposal

## Why

The whole-spec review of 2026-12-02 (`docs/reviews/spec-review/2026-12-02-all.md`) found
eight gaps in the contract, which the user accepted as proposed (B-119). One is major
(F-01): a full date in the past given without a time of day, such as `--due 2020-01-01`,
falls under no requirement. The others are a contradiction about when the data location is
created (F-02), rules stated twice or in the wrong spec (F-03, F-06, F-07), refusals whose
form and order are not specified (F-04), "non-zero" where the exit status is known (F-05),
and task-show's stale Purpose (F-08). The Lead's probes of 2026-12-02, on a throwaway data
directory, found that the code already behaves as each fix states. This change only states
it and adds the tests.

## What Changes

Specs only. The behavior already holds and no product code changes:

- **due-expressions (F-01, F-03, F-05):** "A due time must be in the future" now excludes
  only today's date without a time of day, so a past date without one is refused like any
  past time. The new scenario "Past date without a time of day" expects `tq: The due time
  2020-01-01 09:00 is in the past or now. It must be in the future.` and status 1.
  "Impossible calendar value" moves under "A date or time outside the calendar or the
  clock lists the accepted forms" and checks the `is not a real date and time.` line. The
  rest of "An unrecognized due expression is refused" returns as "A due expression in no
  accepted form is refused". Every refusal of a due value says status 1.
- **task-storage (F-02):** a new requirement, "Which commands create the data location",
  says a command that reads or changes the tasks creates the data location, unless
  failure-reporting refuses it first. `watch --once`, a usage error, a mistake typed to
  `add`, `when` and `--help` create nothing. The scenario "First run" moves to it, and it
  gains "Listing on the first run creates the data location", "Due preview and help
  create no data location" and "A mistake typed to add on the first run creates no data
  location". The crash requirement
  loses the first-run clause and returns as "A stored task survives interrupts and
  crashes".
- **task-completion, task-removal, task-purge (F-04, F-05):** one error names every
  unknown ID, each once, in the order first given (`tq: There is no task #8. There is no
  task #7.`). For `done`, `undo` and `purge`, unknown IDs are checked before tasks in the
  bin, or not in the bin for `purge`, and the bin refusals say so too. A refusal for
  unknown IDs prints nothing on standard output: `tq rm 1 7` with #1 already in the bin
  prints only the error. Ten new scenarios. The unknown-ID, bin and 1000-ID refusals say
  status 1.
- **task-capture, task-list, due-preview (F-05, F-07):** an empty title and a refused
  `when` expression say status 1. `add`'s and `list`'s usage errors say status 2. The
  confirmation's due time is defined once, in "Confirmation names the interpreted due
  time".
- **failure-reporting, task-reminders (F-06):** "A watch cut off by a closed pipe has
  counted its reminders" moves to task-reminders whole, with its scenario. Its quiet end
  with status 141 already follows "A closed output pipe ends quietly", which stays in
  failure-reporting.
- **task-show (F-08) and task-storage, at archive:** task-show's Purpose names the task ID
  form, its ID limit and the hint for a command name after the IDs; task-storage's names
  which commands create the data location.

failure-reporting's failures of the surroundings (storage, a Windows mount) keep
"non-zero", which leaves their status open on purpose, as the review proposed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `due-expressions`, `due-preview`, `task-capture`, `task-list`, `task-completion`,
  `task-removal`, `task-purge`, `task-storage`, `failure-reporting`, `task-reminders`:
  the spec fixes above. `task-show`: its Purpose, at archive.

## Impact

- Code: none expected.
- Tests: the Gherkin of every changed and new scenario. "Reader of watch output goes away"
  moves from `failure_reporting.feature` to `task_reminders.feature`.
- Docs: none. README states no exit statuses per refusal.
- Decisions: no ADR. The change contradicts no accepted ADR.
- Backlog: completes B-119.
- Risks: none above low (design, "Risks").
