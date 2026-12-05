# Spec review: close-spec-review-findings-2, 2026-12-04

- run: `[close-spec-review-findings-2] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/close-spec-review-findings-2/specs/due-expressions/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/failure-reporting/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/task-capture/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/task-duplication/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/task-list/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/task-purge/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/task-reminders/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/task-rescheduling/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/task-show/spec.md`, `openspec/changes/close-spec-review-findings-2/specs/task-storage/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 10, archives-since-last-review 1

## Report

Scope: I reviewed the ten delta specs of `close-spec-review-findings-2`, all read in full. For each of the ten capabilities I read the main spec's Purpose and requirement headings. I read a main requirement in full where a MODIFIED block replaces it or where a term overlaps: all of task-capture, task-show, task-storage, task-rescheduling and task-duplication, and the relevant parts of failure-reporting, task-reminders, task-list, task-purge and due-expressions.

Verdict: the deltas do what B-131 set out to do. Every MODIFIED block keeps its old scenarios, and every new scenario has a positive outcome. No finding is a blocker or major. The weak spots are:
- the new "waits up to five seconds" rule, which has no stated exception for `watch` and is restated (and pointed elsewhere) in task-list and task-purge;
- boundary cases of the new task-ID-form rule that no scenario covers;
- a crash scenario whose WHEN still lets a test choose a trivial interrupt point.

The candidate script's `implementation-term` hit is dismissed (see below).

### F-01 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-2/specs/task-storage/spec.md:20
- evidence: "The system SHALL make a command that changes tasks wait up to five seconds for another program's write lock on the task database, and then do its work." Against task-reminders (main, line 128): "When another program keeps the task database locked, `tq watch --once` SHALL print nothing, remind no task, and exit with status 0 within one second". Also line 156: "The system SHALL skip a `watch` check, without a message, when another program keeps the task database locked".
- why: a watch check records that a task was reminded, so it changes stored task state. Read literally, the new SHALL makes `tq watch --once` wait up to five seconds on a locked database, while task-reminders says it ends within one second. failure-reporting's "Storage failures are reported in one line" names watch as "the one exception". The new requirement names none, so a test written from it alone cannot tell whether watch is in scope.
- proposal: add to the requirement: "A `watch` check does not wait; it is skipped as task-reminders says."

### F-02 overlap-or-contradiction | minor | confidence high
- where: openspec/changes/close-spec-review-findings-2/specs/task-list/spec.md:4; openspec/changes/close-spec-review-findings-2/specs/task-purge/spec.md:4
- evidence: task-list: "A command that changes tasks, and the first use of a database that has to be created or upgraded, still wait for the lock, as the failure-reporting scenario \"Database busy for too long\" says". task-purge: "erasing still waits for it, as for any change". The new task-storage requirement: "The system SHALL make a command that changes tasks wait up to five seconds for another program's write lock".
- why: this change adds a single requirement that defines the wait. task-list, which this change also modifies, still restates the wait and points to a failure-reporting scenario, which only covers the case past five seconds. task-purge relies on an unnamed "as for any change". A later change to the wait (another timeout, an exception for watch) has three places to keep in line.
- proposal: in both deltas, point to task-storage's "A changing command waits up to five seconds for a writer" instead of restating it. For task-list, for example: "A command that changes tasks, and the first use of a database that has to be created or upgraded, wait as task-storage's \"A changing command waits up to five seconds for a writer\" says."

### F-03 coverage-gap | minor | confidence high
- where: openspec/changes/close-spec-review-findings-2/specs/task-show/spec.md:16
- evidence: "An ID of any length that names no task SHALL be refused by the task ID form, with or without `--due`"
- why: neither new scenario covers "any length" or "with `--due`". Both run the plain show form with short IDs (`tq 0`, `tq 007`). The sibling requirements in task-completion, task-removal and task-purge each test `99999999999999999999`, a value that can overflow integer handling. A user can type `tq 99999999999999999999` or `tq 007 --due +1h`.
- proposal: add a scenario "A very long unknown ID refused by the ID form": `tq 1 99999999999999999999` prints an error saying there is no task #99999999999999999999, exit status 1. Also add a `--due` case, such as `tq 007 --due +1h` printing `tq: There is no task #7.` with exit status 1.

### F-04 ambiguous-wording | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-2/specs/task-storage/spec.md:8
- evidence: "**WHEN** `tq add second` is interrupted before it prints its confirmation"
- why: the WHEN does not say how (an interrupt or a kill) or where the command is stopped. A test that stops `tq add second` before it opens the database meets the THEN ("either only the line `#1  -  -  first`, or ...") however non-atomic the write is. The design ("What interrupted means (F-07)") says the test kills a writer in the middle of its write, but the contract does not say so. The requirement also names "crashing", and no scenario exercises a crash as such.
- proposal: "**WHEN** `tq add second` is killed after it has started writing the task and before it has finished".

### F-05 stale-purpose | minor | confidence high
- where: openspec/specs/task-storage/spec.md:5
- evidence: "Says where `tq` keeps the tasks, which commands create the data location, and that a stored task survives an interrupt or a crash."
- why: after archive, task-storage also holds the ADDED "A changing command waits up to five seconds for a writer", which the Purpose does not mention. The design plans an archive edit for failure-reporting's Purpose only ("The Purpose of failure-reporting (F-01) is not part of a delta either"), not for this one.
- proposal: at archive, add "and that a changing command waits up to five seconds for another program's write lock" to the task-storage Purpose, in the same Lead edit as failure-reporting's.

### F-06 coverage-gap | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-2/specs/task-rescheduling/spec.md:46
- evidence: "The checks run in that order; the first that fails names its tasks in the order given: unknown ones as `done` does, those in the bin with `done`'s hint"
- why: three checks give three pairs. The scenarios cover unknown before done and, new here, bin before done. Unknown before bin is not covered. A user can run `tq 1 7 --due +1h` with task 1 in the bin; that order could be reversed without any scenario failing.
- proposal: add "Unknown ID refused by reschedule before a task in the bin": task 1 in the bin, `tq 1 7 --due +1h` makes standard error the line `tq: There is no task #7.`, exit status 1, and `tq list --bin` prints a line starting `#1`.

### F-07 coverage-gap | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-2/specs/task-capture/spec.md:12
- evidence: "The system SHALL read all words after `--due`, up to the next option or a `--` separator, as one due expression ... `--due` with no due words SHALL be a usage error, exit status 2."
- why: the only scenario for "no due words" puts `--due` at the end of the line (`tq add call --due`). The requirement also ends the due words at "the next option or a `--` separator". So `tq add call --due -p high` and `tq add --due -- call` give zero due words too, and a user can easily type them. No scenario says whether they are the same usage error or are read some other way (for example `-p` taken as a dash title word).
- proposal: add `tq add call --due -p high` (and optionally `tq add --due -- call`) to "Due option without a value refused by add" as a "runs each of" list, with the same THEN.

### F-08 ambiguous-wording | minor | confidence low
- where: openspec/changes/close-spec-review-findings-2/specs/task-list/spec.md:4 (the same wording is at task-purge/spec.md:4 and task-show/spec.md:4)
- evidence: "a task database that this version of `tq` has already opened (so it needs no upgrade)"
- why: "has already opened" can be read as "opened earlier in this same command". That reading covers every database, including one being created or upgraded in this run, which the same requirement then says still waits. The parenthesis settles the meaning, but the main clause does not.
- proposal: "a task database that an earlier run of this version of `tq` has already opened (so it needs no upgrade)".

Dismissed:
- The candidate script's `implementation-term` hit at task-capture/spec.md:74 (`XDG_DATA_HOME`): it is an environment variable the user sets and the error names, so it is user-visible behavior, not a build detail.
- failure-reporting's stale Purpose ("an `add` cut off while asking for the title stores nothing"): not reported, because design D2 plans the rewording at archive.
- The old "due value" scenario names in the deltas: not reported, because design D2 plans the five renames at archive.

Known and accepted
- none (the list has no entries)

Widened to:
- openspec/changes/close-spec-review-findings-2/proposal.md: what each delta is meant to fix (F-01 to F-12), so I could judge the deltas against it.
- openspec/changes/close-spec-review-findings-2/design.md lines 73-102: the scenario renames and the Purpose plan, so I would not report planned archive edits; and the meaning of "interrupted" (F-04).
- A grep of openspec/specs for "leading zero" and for IDs of 12 or more digits (7 + 9 hits): how the sibling unknown-ID requirements are tested (F-03).
- A grep of openspec/specs and the change for "due value": how much of the old term is left and what is planned for it.

## Work record
- backlog: B-131
- tasks: none
- findings: F-01 minor, F-02 minor, F-03 minor, F-04 minor, F-05 minor, F-06 minor, F-07 minor, F-08 minor

## Decisions

- F-01: accepted, fixed in close-spec-review-findings-2
- F-02: accepted, fixed in close-spec-review-findings-2
- F-03: accepted, fixed in close-spec-review-findings-2 (probed: `tq 99999999999999999999` and `tq 007 --due +1h` already refuse as proposed; the scenario uses `tq 99999999999999999999` alone)
- F-04: accepted, fixed in close-spec-review-findings-2 ("killed while it writes the task, before it has finished")
- F-05: accepted, fixed in close-spec-review-findings-2 (a Lead edit of task-storage's Purpose at archive, task 4.3)
- F-06: accepted, fixed in close-spec-review-findings-2 (probed: `tq 1 7 --due +1h` with #1 in the bin gives `tq: There is no task #7.`)
- F-07: accepted, fixed in close-spec-review-findings-2 (probed: both added command lines are usage errors, status 2)
- F-08: accepted, fixed in close-spec-review-findings-2
