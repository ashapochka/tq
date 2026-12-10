# Proposal

## Why

The whole-spec review of 2026-12-10 (`docs/reviews/spec-review/2026-12-10-all.md`) found six
places where a spec's wording could be read two ways by a test, and the user accepted them
(B-193). F-01: "Reject ambiguous numeric dates" says the order of day and month "cannot be
known", but `25/11` has a day above twelve and tq refuses it all the same. F-02: "Month-name
dates" says "the earliest year for which the due time is in the future", which leaves `feb 29`
open. F-05: "Reading the tasks does not wait for a writer" claims every view, and a scenario
checks only the default and the done view, not the bin. F-06: "Reschedule tasks with --due"
says `--due` takes "a due time", though it takes any due expression or `none`. F-07: "A new
due time is read as add reads it" says "other times stay as they were", which names no time
that exists. F-08: "Purge of the whole bin erases only what it listed" ties the erasure to
a printed list, though the erased tasks are the ones read from the bin.

The Lead's probes of 2026-12-10 showed that tq already behaves one way in each case, so each
wording gets the meaning tq has. This change edits specs, Gherkin and tests only.

## What Changes

Specs and Gherkin only; no behavior changes and no product code changes:

- **due-expressions (F-01):** "Reject ambiguous numeric dates" refuses a numeric date that
  does not start with a four-digit year, and gains the scenario "Day above twelve in a numeric
  date refused" (`25/11`).
- **due-expressions (F-02):** "Month-name dates" uses the earliest year in which the day exists
  and the due time is in the future, so that `feb 29` is the next leap day, and gains the
  scenario "Leap day without a year".
- **task-list (F-05):** "Reading the tasks does not wait for a writer" gains the scenario
  "Listing the bin view while another program writes". Its text is unchanged.
- **task-rescheduling (F-06):** "Reschedule tasks with --due" says `--due` takes a due
  expression or `none`. Scenarios unchanged.
- **task-rescheduling (F-07):** "A new due time is read as add reads it" says the priority and
  title stay as they were. Scenarios unchanged.
- **task-purge (F-08):** "Purge of the whole bin erases only what it listed" says that
  `purge --all` erases only the tasks in the bin when it read them.
- **From the change's spec review:** "Month-name dates" refuses a day missing from the year
  given or from every year (`feb 29 2027`, `feb 30`), "Default time for date-only input"
  defers to it for a month and day without a year (`feb 29` on a leap day after 09:00), and
  task-purge gains a scenario for a task erased by another purge while `purge --all` asks.
  Each is behavior tq already has; four scenarios more.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `due-expressions`, `task-list`, `task-rescheduling`, `task-purge`: the wording above.

## Impact

- Code: none.
- Specs and tests: the four delta specs, and seven new Gherkin scenarios in
  `tests/product/features/due_expressions.feature`, `task_list.feature` and `task_purge.feature`, with their steps
  if one is missing (design, D3).
- Docs: the README's line on numeric dates names `25/11` and says every numeric date without a leading year is refused, and its line on date-only input says a month and day moves to the next time it comes round (`feb 29` to the next leap year); the dates convention (`.claude/rules/dates.md`) says the same of numeric dates (corrected during apply and the code review). Decisions: no new ADR.
- Backlog: `Backlog: B-193`.
- Risks: see the design ("Risks").
