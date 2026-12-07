# Spec review: close-spec-review-findings-3, 2026-12-07

- run: `[close-spec-review-findings-3] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/close-spec-review-findings-3/specs/due-expressions/spec.md`, `openspec/changes/close-spec-review-findings-3/specs/failure-reporting/spec.md`, `openspec/changes/close-spec-review-findings-3/specs/program-help/spec.md`, `openspec/changes/close-spec-review-findings-3/specs/task-capture/spec.md`, `openspec/changes/close-spec-review-findings-3/specs/task-reminders/spec.md`, `openspec/changes/close-spec-review-findings-3/specs/task-show/spec.md`, `openspec/changes/close-spec-review-findings-3/specs/task-storage/spec.md`, and the main specs of those seven capabilities (Purpose and headings)
- candidates: negative-only-outcome 1 ("none"), implementation-term 8, terminology 1 ("none"), sizes 7, archives-since-last-review 1 ("0 archives since the last review")

## Report

I reviewed the seven delta specs of `close-spec-review-findings-3` in full. For each capability they modify, I read the Purpose and requirement headings of the main spec, and read in full the main-spec requirements that could overlap. The change does what it sets out to do. All 12 "non-zero status" lines now say status 1, and no "non-zero" wording is left in a requirement or scenario these deltas replace. Every new scenario has a positive, observable outcome. I found five minor defects, all in the new task-capture and task-show wording. Nothing blocks writing the tests, but F-01 to F-04 would each let a test fix behavior the contract does not settle.

### F-01 ambiguous-wording | minor | confidence high
- where: openspec/changes/close-spec-review-findings-3/specs/task-capture/spec.md:54
- evidence: "**GIVEN** the user may not enter the data location's folder"
- why: task-storage defines the data location as a folder ("The data location SHALL be the folder `tq` in the folder that `XDG_DATA_HOME` names"). So "the data location's folder" can be read as the folder that contains the data location (the `XDG_DATA_HOME` folder). A test writer who removes permissions there sets up a different failure: the data location cannot be entered or created through its parent. The expected line then may not be the one the scenario quotes. The same requirement says "one that cannot be entered", and failure-reporting's matching scenario says "the user has no permission at all on the data location".
- proposal: Write "**GIVEN** the data location holds a task database, and the user has no permission at all on the data location: not to enter it, list it or write to it", reusing failure-reporting's wording at "Data location that cannot be opened reported".

### F-02 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-3/specs/task-capture/spec.md:4 and :29
- evidence: task-capture: "An unrecognized due expression whose first words read as a due time SHALL be refused with an error that names those words and says to put the title first or write `--` after the due time"; scenario: "the error ends with `Only 'fri 5pm' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`". due-expressions (main, "A due expression in no accepted form is refused"): "The system SHALL reject a due expression that matches none of the accepted forms, with an error that lists the accepted forms and exit status 1".
- why: `fri 5pm dentist` matches none of the accepted forms, so both requirements claim its error. due-expressions says the error lists the accepted forms. task-capture gives a different message and fixes only how it ends. Neither spec says whether the list of accepted forms also appears, so a test from either one can fail against code that passes the other.
- proposal: In task-capture's requirement, say how the two relate. Either "...is refused, with the error due-expressions gives for a due expression in no accepted form, ending with a sentence that names those words..." or "...is refused, in place of the list of accepted forms, with an error that...". Add an outcome to "Title words on both sides of the due expression" that checks the chosen one.

### F-03 coverage-gap | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-3/specs/task-capture/spec.md:16-19
- evidence: requirement: "names those words and says to put the title first or write `--` after the due time, with or without title words before `--due`"; scenario "Due words before the title without a separator": "**AND** the command prints an error mentioning the `--` separator and exits with status 1"
- why: The requirement now promises the same message in both cases: with and without title words before `--due`. Only the "with" case (`tq add call --due fri 5pm dentist`) checks that the words are named. For `tq add --due tomorrow 9am call dentist`, the scenario still passes with any error that contains `--`, including the old generic one. The "without title words" half of the new clause is therefore never checked.
- proposal: Tighten that scenario's THEN to "the error ends with `Only 'tomorrow 9am' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`". The scenario's name does not change.

### F-04 ambiguous-wording | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-3/specs/task-capture/spec.md:4
- evidence: "An unrecognized due expression whose first words read as a due time SHALL be refused with an error that names those words"
- why: "first words" does not say how many. In `fri 5pm dentist`, both `fri` and `fri 5pm` read as a due time. Only the scenario shows that the longest run is meant ("Only 'fri 5pm' reads as a due time"). For an input like `tomorrow 9am call`, a test cannot decide from the requirement which words the error must name.
- proposal: "...whose leading words read as a due time SHALL be refused with an error that names the longest run of leading words that reads as a due time...".

### F-05 coverage-gap | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-3/specs/task-show/spec.md:25 and :47-50
- evidence: "refused by the task ID form, with or without `--due`, ... Several unknown IDs SHALL be named in one line, each once, in the order first given"; the only scenario is "**WHEN** the user runs `tq 8 7 8`"
- why: The requirement covers rescheduling (`--due`) too, and a user can easily type `tq 8 7 --due +1h`. Its only several-ID scenario runs without `--due`, and task-rescheduling has scenarios for single unknown IDs only (task-rescheduling/spec.md:106, :124). So the one-line, each-once, first-given-order rule is never exercised on the `--due` path.
- proposal: Add a scenario beside the existing one, for example "Several unknown IDs refused by the ID form with --due": WHEN `tq 8 7 8 --due +1h`, THEN standard error is the line `tq: There is no task #8. There is no task #7.`, AND the command exits with status 1.

Dismissed candidates: the `implementation-term` hits for `XDG_DATA_HOME` (failure-reporting :16, :34, :39, :47, :54, :68, :75; task-capture :48) are not leaks. It is the environment variable the user sets to choose the data location, and task-storage already defines the data location through it. The new task-reminders scenario "A task whose due time was removed is not reminded" largely repeats the undated case of "Only active tasks with a due time are reminded". I did not report it: the requirement sentence it covers already stood in the main spec, so this is existing redundancy that works.

Known and accepted
- none (the accepted list has no entries)

Widened to:
- openspec/changes/close-spec-review-findings-3/proposal.md: to tell which scenarios and clauses are new
- STRUCTURE.md (one search): to find the spec-authoring rules entry in the map
- openspec/specs/task-completion, task-purge, task-removal (one search for "There is no task"): to check that the new several-unknown-IDs rule matches how `done` names them; it does
- openspec/specs/task-rescheduling/spec.md (one search): to see whether several unknown IDs with `--due` are covered elsewhere (F-05)

## Work record
- backlog: B-154
- tasks: none
- findings: F-01 minor, F-02 minor, F-03 minor, F-04 minor, F-05 minor

## Decisions

F-01: accepted, fixed in close-spec-review-findings-3
F-02: accepted, fixed in close-spec-review-findings-3
F-03: accepted, fixed in close-spec-review-findings-3
F-04: accepted, fixed in close-spec-review-findings-3
F-05: accepted, fixed in close-spec-review-findings-3
