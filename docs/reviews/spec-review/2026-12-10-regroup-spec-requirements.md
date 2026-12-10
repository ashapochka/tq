# Spec review: regroup-spec-requirements, 2026-12-10

- run: `[regroup-spec-requirements] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/regroup-spec-requirements/specs/due-expressions/spec.md`, `openspec/changes/regroup-spec-requirements/specs/failure-reporting/spec.md`, `openspec/changes/regroup-spec-requirements/specs/program-help/spec.md`, `openspec/changes/regroup-spec-requirements/specs/task-completion/spec.md`, `openspec/changes/regroup-spec-requirements/specs/task-priority/spec.md`, `openspec/changes/regroup-spec-requirements/specs/task-reminders/spec.md`, `openspec/changes/regroup-spec-requirements/specs/task-rescheduling/spec.md`, `openspec/changes/regroup-spec-requirements/specs/task-show/spec.md`, `openspec/changes/regroup-spec-requirements/specs/task-storage/spec.md`, and the main specs of the same nine capabilities
- candidates: negative-only-outcome (none), implementation-term (none), terminology (none), sizes (9 delta specs), archives-since-last-review (0 archives since the last review)

## Report

I reviewed the 9 delta specs of `regroup-spec-requirements`. I compared each one with the Purpose, the requirement headings and the requirements it moves or modifies in its main spec. Verdict: the moves are faithful. Each moved requirement and its scenarios match the main text word for word, except for the pointer edits listed in design D2. The rules now have one home each, and I found no contradiction. Two clauses this change adds or changes have no scenario: the missing-database case in `tq watch --once`, and `-h` in the task ID form. Five smaller wording and coverage points follow. All findings are minor. None needs a behavior change.

### F-01 coverage-gap | minor | confidence high
- where: openspec/changes/regroup-spec-requirements/specs/task-reminders/spec.md:4
- evidence: "When the data location or the task database does not exist, `tq watch --once` SHALL create neither, print nothing and exit with status 0."
- why: The only scenario, "A quick check creates no database", starts with the data location missing. A user who deletes `tq.db` to start over has a data location with no task database, and no scenario covers that case. If the code only checks that the folder exists and then opens (and so creates) `tq.db`, it passes every scenario. The design says the missing location is "the stronger case of the two", but a test of that case does not test the database branch.
- proposal: Inside the MODIFIED block, add "Scenario: A quick check creates no task database in an existing data location". GIVEN the data location exists and holds no task database. WHEN the user runs `tq watch --once`. THEN the command exits with status 0, standard output and standard error are empty, and the data location still holds no task database.

### F-02 coverage-gap | minor | confidence high
- where: openspec/changes/regroup-spec-requirements/specs/task-show/spec.md:4
- evidence: "Its only options SHALL be `--due`, besides `--help` and `-h` as program-help says"
- why: This change adds `-h`, but the only help scenario of the ID form runs `tq 1 --help`. I searched every main spec: the only scenario that uses `-h` is program-help's `tq -h` with no command. So `tq 1 -h` is never exercised. A wrong parse, such as a usage error with exit status 2 or an unknown option, would pass every test.
- proposal: Add "Scenario: Short help for the task ID form" beside "Help for the task ID form". GIVEN the user has added `tq add buy milk`. WHEN the user runs `tq 1 -h`. THEN standard output starts with `usage: tq ID [ID ...] [--due WORD [WORD ...]]`, standard output holds no line with `buy milk`, and the command exits with status 0. Do not change the existing scenario.

### F-03 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/regroup-spec-requirements/specs/task-show/spec.md:20
- evidence: "#### Scenario: Unknown ID refused by the ID form" (under "Show tasks by ID", whose text has no SHALL about unknown IDs), against openspec/specs/task-show/spec.md:158, "An ID of any length that names no task SHALL be refused by the task ID form, with or without `--due`, with `tq: There is no task #<number>.`"
- why: The point of B-170 is one home for the unknown-ID message, and design D2 says "task-show holds one unknown-ID requirement only". But "Show tasks by ID" still holds an unknown-ID scenario that its own text does not back. Task-rescheduling's new pointer, "unknown ones as task-show says", therefore has two places to land. A future edit to one of them can drift from the other.
- proposal: In a later change, move the scenario, with its name unchanged, to "An unknown ID in the task ID form is named without leading zeros", together with its Gherkin requirement comment. Or accept the redundancy as it stands.

### F-04 ambiguous-wording | minor | confidence medium
- where: openspec/changes/regroup-spec-requirements/specs/task-storage/spec.md:27
- evidence: "#### Scenario: Upgrade interrupted" (beside line 12, "#### Scenario: Completion upgrade interrupted")
- why: In task-priority this name was clear because that spec had only one upgrade. In task-storage it now sits beside a second upgrade. The requirement was renamed "so that its name says which upgrade" (design D2), but its scenario was not, so a reader of the traceability key cannot tell which upgrade this scenario is about.
- proposal: Rename the scenario to "Priority upgrade interrupted", in the delta and in the moved Gherkin block, in the same move. This is a rename only, with the same body.

### F-05 coverage-gap | minor | confidence medium
- where: openspec/changes/regroup-spec-requirements/specs/due-expressions/spec.md:4
- evidence: "SHALL print the warning line ... on standard error before anything else, and SHALL go on with the command, reading and showing times in UTC, with the exit status the command has without the warning."
- why: The one warning scenario runs a command that succeeds, so standard error holds only the warning. Two clauses are never exercised: "before anything else" (the order of the warning and a later error line) and an exit status that is not 0. A user with a bad `TZ` who also mistypes a due expression hits both.
- proposal: Add "Scenario: Unknown time zone warned about before an error". GIVEN `TZ` is set to `Nowhere/Land`. WHEN the user runs `tq when blah`. THEN the first line of standard error is the warning line, followed by the error that lists the accepted forms, and the command exits with the status `tq when blah` has with a known time zone.

### F-06 coverage-gap | minor | confidence medium
- where: openspec/changes/regroup-spec-requirements/specs/task-reminders/spec.md:32
- evidence: "When the program reading the output of `watch` goes away, the system SHALL count every task of the check it was printing as reminded"
- why: The requirement covers `watch`, but the one scenario runs `tq watch --once`. A user who runs plain `tq watch` piped into `head` or `grep` and quits the reader hits the long-running loop. No scenario says that this ends with exit status 141 and counts the check's tasks as reminded.
- proposal: Add "Scenario: Reader of a running watch goes away". GIVEN a task came due. WHEN the user runs `tq watch` and the reader closes the pipe after the first reminder. THEN nothing is written to standard error, the command exits with status 141, and a following `tq watch --once` prints nothing.

### F-07 stale-purpose | minor | confidence low
- where: openspec/specs/task-completion/spec.md:5
- evidence: "and without risk to the tasks already stored"
- why: Hypothesis: this phrase described the upgrade requirement "Tasks from before completion and removal existed stay active", which this change moves to task-storage. Design D4 rewrites the Purposes of failure-reporting, program-help, due-expressions and task-storage only, so task-completion's Purpose would still promise something it no longer holds. If the phrase means the refusals that "change nothing", it still stands.
- proposal: At CLOSE, either add task-completion to the D4 Purpose rewrites and drop the phrase, or confirm that it refers to the "change nothing" refusals and leave it.

## Known and accepted
None: `openspec/spec-review-accepted.md` has no entries.

Widened to:
- openspec/changes/regroup-spec-requirements/proposal.md and design.md: the intended moves, the pointer edits and the Purposes due at CLOSE (D2, D4).
- openspec/specs (search for `-h`, 4 hits): whether any scenario exercises `-h` on the task ID form, for F-02.
- openspec/specs (count search for other changing commands, 1 hit): whether the closed-pipe requirement's command list misses a command that changes tasks; it misses none.

## Work record
- backlog: B-170, B-132, B-192
- tasks: none
- findings: F-01 minor, F-02 minor, F-03 minor, F-04 minor, F-05 minor, F-06 minor, F-07 minor

## Decisions

Triaged by the Lead (`change-lifecycle`, findings policy; a run the user picked, L-73):

F-01: accepted, fixed in regroup-spec-requirements
F-02: accepted, fixed in regroup-spec-requirements
F-03: deferred, B-194
F-04: accepted, fixed in regroup-spec-requirements
F-05: accepted, fixed in regroup-spec-requirements
F-06: deferred, B-195
F-07: accepted, fixed in regroup-spec-requirements
