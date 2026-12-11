# Spec review: place-show-and-watch-scenarios, 2026-12-11

- run: `[place-show-and-watch-scenarios] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/place-show-and-watch-scenarios/specs/task-show/spec.md`, `openspec/changes/place-show-and-watch-scenarios/specs/task-reminders/spec.md`, `openspec/specs/task-show/spec.md`, `openspec/specs/task-reminders/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 2, archives-since-last-review 1

## Report

I reviewed the two delta specs of `place-show-and-watch-scenarios` in full: task-show's "Show tasks by ID" and task-reminders' "A watch cut off by a closed pipe has counted its reminders". I also read the Purpose and requirement headings of both main specs, the main text of both modified requirements, and the requirement in program-help that the reminders delta cites. Both deltas do what they set out to do. B-194's scenario now has a clause in its requirement, and B-195's running watch now has a scenario with positive outcomes: exit 141, the start line on standard error, and a second check that prints nothing. All earlier scenarios are kept under the same names. The candidate script found nothing, and I agree. Reading the text myself, I found three minor defects: one wording gap in task-show and two in task-reminders.

### F-01 coverage-gap | minor | confidence medium
- where: openspec/changes/place-show-and-watch-scenarios/specs/task-reminders/spec.md:4
- evidence: "the system SHALL count every task of the check it was printing as reminded"
- why: The requirement promises "every task of the check", but in both scenarios the cut-off check holds only one task: `call mom` in "Reader of watch output goes away" and `pay rent` at 09:01 in "Reader of a running watch goes away". Suppose a build marks each task just before printing its line and stops at the first failed write. It passes both scenarios, but it leaves the rest of the check unreminded, and they are reminded again later. A user can hit this with `tq watch --once | head -n 1` when two or more tasks are due.
- proposal: Add a scenario with two tasks due in the same check. Example: add `call mom --due today 09:00` and `pay rent --due today 09:00`, set the time to 10:00, and run `tq watch --once` with its reader already closed. THEN exit status 141, and a second `tq watch --once` exits 0 and prints nothing.

### F-02 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/place-show-and-watch-scenarios/specs/task-reminders/spec.md:4 and openspec/specs/program-help/spec.md:161
- evidence: task-reminders: "end as program-help's \"A closed output pipe ends quietly\" says, with exit status 141 and nothing written to standard error after the start line". program-help: "The system SHALL stop with exit status 141, writing nothing on standard error but its prompts, when the program reading its output stops reading before the output is complete."
- why: The delta now allows the start line on standard error, which the new scenario checks ("standard error holds only the line `Watching for due tasks every 30 seconds. ...`"). The requirement it defers to allows nothing on standard error "but its prompts", and the start line is not a prompt. So the two texts disagree, unless "writing nothing" is read as meaning only after the reader leaves, and neither text says that. "after the start line" also has nothing to refer to for `tq watch --once`, which by "One quick check for a shell prompt" prints no start line.
- proposal: In task-reminders, say "nothing written to standard error but the start line `watch` printed when it started (`watch --once` prints none)". Then either say in program-help that lines written before the reader left are not counted, or stop deferring to program-help for the standard-error part. The program-help edit is outside this change's delta, so it would need the Lead's decision.

### F-03 ambiguous-wording | minor | confidence medium
- where: openspec/changes/place-show-and-watch-scenarios/specs/task-show/spec.md:4
- evidence: "Without `--due`, it SHALL print each named task's line on standard output, in the order first given, a repeated ID once, change nothing and exit 0; unknown IDs are refused as \"An unknown ID in the task ID form is named without leading zeros\" says."
- why: The scenario this clause places, "Unknown ID refused by the ID form" (`tq 1 7`), requires "standard output is empty". So when known and unknown IDs are mixed, task #1 must not be printed. Neither this text nor the cited requirement ("SHALL be refused ... with `tq: There is no task #<number>.` ... and exit status 1") says that a refusal prints no task. Read literally, "print each named task's line" plus "unknown IDs are refused" allows printing #1 and then refusing #7. The scenario states a rule the text does not.
- proposal: Write "unknown IDs are refused, and no task is printed, as \"An unknown ID in the task ID form is named without leading zeros\" says". Alternatively, add "printing no task" to the cited requirement.

Known and accepted
- none: the accepted list has no entries.

Widened to:
- openspec/specs/program-help/spec.md, requirement "A closed output pipe ends quietly" (lines 160-161): the reminders delta cites it by name.
- openspec/specs/task-reminders/spec.md, "Watch reminds each task when it comes due" (lines 9-41): to check that the start line and the 30-second check times match the new scenario's timing.
- openspec/changes/place-show-and-watch-scenarios/proposal.md: to confirm the change does not mean to change behavior or scenarios.

## Work record
- backlog: B-194, B-195
- tasks: none
- findings: F-01 minor, F-02 minor, F-03 minor

## Decisions

- F-01: accepted, fixed in place-show-and-watch-scenarios (the scenario "Reader goes away from a check of two tasks", probed first)
- F-02: accepted, fixed in place-show-and-watch-scenarios (task-reminders no longer defers the standard-error part to program-help; it names the start line and says `watch --once` prints none)
- F-03: accepted, fixed in place-show-and-watch-scenarios ("with an unknown ID it prints none and refuses as ... says")
