# Proposal

## Why

The whole-spec review of 2026-12-08 (`docs/reviews/spec-review/2026-12-08-all.md`) found
two major gaps, six minor ones and one terminology drift in the specs of the task ID form,
`dup`, rescheduling and `purge`, and the user accepted them (B-169). F-01: `tq <ID>` and
`tq <ID> --due` have no scenario for an ID of thousands of digits, which `done`, `undo`,
`rm`, `restore` and `purge` have. F-02: `dup` has neither the any-length-ID sentence nor a
scenario for ID 0, leading zeros, a 20-digit ID or a 4400-digit ID. F-03: nothing says
whether `tq 1 --due fri 5pm call` and `tq dup 1 --due fri 5pm call` end their error with
`add`'s advice about a title. F-04: `dup` has no scenario for two `--due` options or for the
ID written as a number in the example of a time. F-05: task-purge quotes its two usage
errors as fragments and `Nothing erased.` without its `tq: ` prefix. F-06: for a repeated ID
the example of a time in rescheduling may or may not repeat it. F-07: purge's lock-free
refusals of an unknown ID or a task not in the bin, and of an empty bin, have no scenario.
F-08: no scenario checks that the titles of shown tasks line up when their due cells differ
in width. F-12: `3` or `"#3"` is written with quotes in task-show and task-duplication,
and without them everywhere else.

The Lead's probes of 2026-12-08 on a throwaway data directory found that the code already
behaves well in every case (design, D1), and the review's decisions say these findings
specify current behavior. This change only states the behavior and adds the tests. F-09 to
F-11 are not here: they are B-170.

## What Changes

Specs, Gherkin and tests only. The behavior already holds and no product code changes:

- **task-show (F-01, F-08, F-12):** "Show tasks by ID" writes `3` or `#3`. "An unknown ID
  in the task ID form is named without leading zeros" gains "An ID of thousands of digits
  is an unknown ID for the ID form" and its twin "with --due". "A shown task's line marks
  its state" gains "Shown tasks' titles line up" and, from the change's spec review, "A task
  in the bin past its due time is not shown overdue". At archive, its Purpose names the
  unknown-ID error with or without `--due` and showing without waiting for a writer.
- **task-duplication (F-02, F-03, F-04, F-12):** "Duplicate a task" writes `3` or `#3`,
  says an ID of any length that names no task is refused with the number written without
  leading zeros, and gains "ID 0 is an unknown ID for dup", "An ID with leading zeros is
  named without them by dup", "A very long ID is an unknown ID for dup" and "An ID of
  thousands of digits is an unknown ID for dup". "A copy's due time is read as add reads
  it" gains "A repeated due option keeps the last value in dup" and "The example of a time
  names the ID as a number in dup". A new requirement, "Dup gives no title advice for words
  after a due time", says such words get an error ending with `Only '<words>' reads as a
  due time.` for the longest run that reads as one, and no advice about a title; its
  scenario is "Dup to a due time followed by other words".
- **task-rescheduling (F-03, F-06):** "A new due time is read as add reads it" says the
  example of a time writes every ID as a number, repeats included, and the scenario
  "Reschedule to a day whose default time has passed" repeats an ID in its command. A new
  requirement, "Rescheduling gives no title advice for words after a due time", says what
  dup's says; its scenario is "Reschedule to a due time followed by other words".
- **task-purge (F-05, F-07):** "Purge erases nothing unless the user agrees" says the error
  `tq: Nothing erased.`. "Refuse unknown task IDs and bad command lines for purge" quotes
  the two usage errors as whole lines, and the two scenarios that quote them quote the whole
  line too. "Purge lists its tasks without waiting for a writer" gains "Purge refuses an
  unknown ID while another program writes", "Purge refuses a task not in the bin while
  another program writes" and "Purge of an empty bin while another program writes".

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `task-show`, `task-duplication`, `task-rescheduling`, `task-purge`: the spec fixes above.

## Impact

- Code: none expected.
- Tests: the Gherkin of every new and changed scenario, in the behavior layer, in the
  feature files of the four specs, and the step modules they need; no end-to-end test
  (design, D3).
- Docs: none.
- Decisions: no ADR. The change contradicts no accepted ADR.
- Backlog: `Backlog: B-169`.
- Risks: see the design ("Risks").

## Assumptions

The current behavior is the contract for every finding (the user accepted that at the
grooming of 2026-12-08). One wording choice is confirmed at G1:

- F-06: the example of a time in a reschedule's error repeats a repeated ID as often as it
  was given (`tq 2 2 1 --due today 17:00`), which is what the product prints, rather than
  naming each ID once as the output lines do.
