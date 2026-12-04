# Proposal

## Why

The whole-spec review of 2026-12-04 (`docs/reviews/spec-review/2026-12-04-all.md`) found
twelve gaps in the contract that the user accepted as proposed (B-131); a thirteenth
(F-13, failure-reporting does several jobs) is parked as B-132. Three are major. F-01: the
Purpose of failure-reporting says an `add` cut off while asking for the title stores
nothing, but the requirement and its scenario say the task is stored. F-02: the closed-pipe
requirement leaves out `dup` and the rescheduling form `tq <ID>... --due`. F-03: nothing
says what `tq add call --due` does with no words after `--due`. The nine minor findings are
a task ID form with no rule or scenario for odd IDs (F-04), an overlap at exactly 09:00
(F-05), a wait for a lock that is only a GIVEN (F-06), a vague crash scenario (F-07), a
reminder that is silent at the exact due time (F-08), an untested order of refusals
(F-09), a wording that leaks the schema (F-10), three names for one thing (F-11) and the
word `midnight` with no scenario (F-12). The Lead's probes of 2026-12-04 on a throwaway
data directory found that the code already behaves as each fix states (design, D1). This
change only states it and adds the tests.

## What Changes

Specs, Gherkin and tests only. The behavior already holds and no product code changes:

- **failure-reporting (F-01, F-02, F-11):** the closed-pipe requirement lists `dup` and the
  task ID form with `--due`, with the new scenarios "Reader of dup output goes away" and
  "Reader of reschedule output goes away". "Mistakes in an add command are reported before
  the database is used" says "due expression". Its Purpose is reworded at archive (a delta
  cannot change a Purpose).
- **task-storage (F-06, F-07):** a new requirement, "A changing command waits up to five
  seconds for a writer", with the scenario "Database busy for a moment". "Command
  interrupted during add" gets a concrete GIVEN, WHEN and THEN.
- **task-capture (F-03, F-11):** "Due expression spanning several words" (renamed from "Due
  value ...") says `--due` with no due words is a usage error, status 2, with the scenario
  "Due option without a value refused by add". "A due expression may start with a dash"
  (renamed), "Titles that start with a dash", "Mistakes are reported before the title
  prompt" and "The example of a time is a whole add command" say "due expression".
- **task-show (F-04, F-10):** a new requirement, "An unknown ID in the task ID form is
  named without leading zeros", with the scenarios "ID 0 is an unknown ID for the ID form"
  and "An ID with leading zeros is named without them by the ID form". "Showing tasks does
  not wait for a writer" says "a task database that this version of `tq` has already opened
  (so it needs no upgrade)".
- **task-list, task-purge (F-10):** the same wording in "Reading the tasks does not wait
  for a writer" and "Purge lists its tasks without waiting for a writer".
- **due-expressions (F-05, F-12):** "Default time for date-only input" says "has already
  passed or is now", with the scenario "Today at exactly the default time". "12-hour and
  named times of day" gains "Midnight as a word".
- **task-reminders (F-08):** "Each task is reminded once" says "came due at or before the
  time of the check", with the scenario "Reminded at exactly its due time".
- **task-rescheduling (F-09, F-11):** "Only active tasks are rescheduled" gains "Task in the
  bin refused by reschedule before a done task". "A new due time is read as add reads it"
  says "the words of the due expression" for the echoed words of the example of a time.
- **task-duplication (F-11):** "A copy's due time is read as add reads it" says the same.
- **due-preview, program-help (F-11):** a scenario of each is renamed at archive ("due
  value" becomes "due expression"); a delta cannot carry a scenario rename (design, D2).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `failure-reporting`, `task-storage`, `task-capture`, `task-show`, `task-list`,
  `task-purge`, `due-expressions`, `task-reminders`, `task-rescheduling`,
  `task-duplication`: the spec fixes above. `due-preview`, `program-help`: a scenario
  rename, at archive.

## Impact

- Code: none expected.
- Tests: the Gherkin of every new and changed scenario, and one end-to-end test for
  "Database busy for a moment". The five scenario renames are made at archive, in the main
  specs and the feature files together.
- Docs: none.
- Decisions: no ADR. The change contradicts no accepted ADR.
- Backlog: `Backlog: B-131`. B-132 (F-13, failure-reporting does several jobs) stays
  parked and untouched: its trigger (a split of failure-reporting) is not met, because the
  new wait requirement goes to task-storage and adds nothing to failure-reporting's job
  list.
- Risks: see the design ("Risks").

## Assumptions

- F-06's requirement lives in task-storage, not in failure-reporting: failure-reporting is
  already too broad (F-13), and the wait is a rule about how a change reaches the stored
  tasks.
- The two ADDED requirements (task-show's unknown ID, task-storage's wait) are new
  requirements, not additions to "Show tasks by ID" and "Storage failures are reported in
  one line", because those paragraphs are at or near the 500-character limit of
  `openspec validate --strict`.
