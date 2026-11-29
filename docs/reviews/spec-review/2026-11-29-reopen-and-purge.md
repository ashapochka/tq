# Spec review: reopen-and-purge, 2026-11-29

- run: `[reopen-and-purge] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/reopen-and-purge/specs/task-completion/spec.md`, `openspec/changes/reopen-and-purge/specs/task-removal/spec.md`, `openspec/changes/reopen-and-purge/specs/program-help/spec.md`, `openspec/specs/task-completion/spec.md`, `openspec/specs/task-removal/spec.md`, `openspec/specs/program-help/spec.md`
- candidates: negative-only-outcome 1, implementation-term 0, terminology 0, sizes 3, archives-since-last-review 1

## Report

I reviewed the three delta specs of `reopen-and-purge` in full: task-completion, which adds `undo`; task-removal, which adds `purge`; and program-help, whose modified requirement adds `undo` and `purge` to the command list. I also read the Purpose and requirement headings of every main spec, and in full the main-spec requirements that overlap: all of task-completion, task-removal and program-help; task-list "Show the done tasks" and "Show the bin"; task-capture "Task identifiers are never reused". The deltas are careful and nearly every scenario is testable. Two problems are serious. First, purge contradicts a task-removal requirement that the delta leaves untouched, and the task-removal Purpose. Second, unlike done, rm and restore, neither undo nor purge says what happens with a very long ID. Also, one undo scenario expects a time its GIVEN never sets, and a few points a test cannot decide. The one candidate from the script ("Unknown ID refused by undo") is dismissed at the end.

### F-01 overlap-or-contradiction | major | confidence high
- where: openspec/specs/task-removal/spec.md:37 vs openspec/changes/reopen-and-purge/specs/task-removal/spec.md:4
- evidence: "The system SHALL keep each removed task, with its ID, priority and due time and the time it was removed, which `list --bin` shows" vs "on the answer `y` or `yes`, in any letter case, it SHALL erase them"
- why: after archive, the task-removal spec would hold both rules. One says every removed task is kept and shown by `list --bin`. The other erases removed tasks, and its scenarios end with `tq list --bin` printing `Nothing in the bin.`. A purged task breaks the first rule as written.
- proposal: add a MODIFIED "Removed tasks stay recorded" to the delta that limits it to the time before a purge, e.g. "SHALL keep each removed task, until it is purged, with its ID, priority…". Keep its scenario "A removed task keeps its ID" under the same name.

### F-02 coverage-gap | major | confidence high
- where: openspec/changes/reopen-and-purge/specs/task-completion/spec.md:73 and openspec/changes/reopen-and-purge/specs/task-removal/spec.md:144
- evidence: "Text that is not a task ID, and no ID at all, are usage errors." (undo) and "Text that is not a task ID, no ID and no `--all`, and IDs together with `--all` are usage errors." (purge), against the done and rm/restore rule: "An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros."
- why: done, rm and restore each have a requirement sentence and scenarios for `99999999999999999999`, a 4400-digit ID and `007`. Undo and purge have neither. A user can type `tq undo 99999999999999999999` or `tq purge --yes 007`, and nothing says what they get: an unknown-ID error, a usage error or something else. This is a corner that earlier changes have already had to cover for each command.
- proposal: add the same sentence to both refusal requirements. Add scenarios "A very long ID is an unknown ID for undo", "A very long ID is an unknown ID for purge" and "An ID with leading zeros is named without them by purge", or by undo, modelled on the done ones.

### F-03 ambiguous-wording | major | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-completion/spec.md:22-27
- evidence: "- **AND** `tq list --done` prints the line `#2  -  Tue 24 Nov 08:00  second`"
- why: the THEN expects a completion time of Tue 24 Nov 08:00, but the GIVEN of "Several tasks undone at once" sets neither the local date nor the time. Every other delta scenario that expects a time sets both. On a real machine, or under a different default clock, the THEN is false, so the test depends on a hidden fixture default (spec-writing: "the GIVEN must set that environment").
- proposal: add "**GIVEN** the local date is Tuesday 24 November 2026" and "**AND** the local time is now 08:00" before the adds.

### F-04 stale-purpose | minor | confidence high
- where: openspec/specs/task-removal/spec.md:5
- evidence: "Lets a user take tasks off the active list without losing them: a removed task goes to a bin where it can be reviewed or restored, so removing needs no confirmation"
- why: with purge, the spec covers losing tasks for good, behind a confirmation. The Purpose describes only the bin that cannot lose anything. The task-completion Purpose (line 5, "Lets a user mark tasks finished so they stop cluttering the list…") likewise does not mention putting a done task back with `undo`.
- proposal: during the change, extend both Purposes, e.g. task-removal: "…or restored, and erased for good from the bin after a confirmation"; task-completion: "…and put a done task back on the list".

### F-05 ambiguous-wording | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:4 and :38-43
- evidence: "It SHALL first print the tasks it would erase as `list --bin` shows them and ask … With `--yes` it SHALL erase without asking."
- why: a test cannot tell whether `--yes` skips only the question or also the preview lines. "Purge without asking" checks only that the `erased #1  buy milk` line appears, so either behavior passes it.
- proposal: state it in the requirement, e.g. "With `--yes` it SHALL neither print the tasks nor ask" (or "SHALL print the tasks but not ask"). Add the matching outcome to "Purge without asking".

### F-06 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:63 vs :112
- evidence: "Without `--yes`, when standard input is not a terminal, it SHALL ask nothing, erase nothing, print an error saying it asks before erasing … and exit with status 1." vs "With `--all` and an empty bin it SHALL print `Nothing in the bin.`, ask nothing and exit with status 0."
- why: `tq purge --all` with an empty bin, run from a script with no terminal, meets both rules: one gives exit 1 with an error, the other exit 0. In the same way, `tq purge 7` without a terminal could give the unknown-ID error or the no-terminal error. The spec does not say which check comes first.
- proposal: say which rule wins, e.g. "When standard input is not a terminal and there is something to erase…". Add a scenario for the empty bin without a terminal.

### F-07 ambiguous-wording | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:34
- evidence: "the command prints the lines `erased #3  third` and `erased #1  first`"
- why: the scenario lists them in bin order (latest removal first), but the requirement only says "print one line `erased #<id>  <title>` per task". A test cannot tell whether the order is part of the contract, for `--all` or for `tq purge 3 1`.
- proposal: state the order in the requirement, e.g. "in the order `list --bin` shows them", or word the scenario as an unordered check.

### F-08 coverage-gap | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:112
- evidence: "SHALL NOT erase any task when any named task is not in the bin, including a task taken out of the bin while the question waits for the answer."
- why: the race is specified for tasks named by ID only. With `--all` no task is named. If another terminal restores one of the listed tasks, or removes a new one, before the user answers `y`, nothing says whether purge refuses, erases the rest, or also erases the newly removed task that the user never saw.
- proposal: add a sentence and a scenario for `--all`, e.g. "With `--all` it SHALL erase only the tasks it listed, and SHALL refuse … when one of them has left the bin".

### F-09 coverage-gap | minor | confidence low
- where: openspec/changes/reopen-and-purge/specs/task-completion/spec.md:41
- evidence: "The system SHALL treat an `undo` command for a task that is not done as a success that changes nothing"
- why: `tq undo 1 2`, with #1 done and #2 active, is an easy mistake. The spec does not say whether #1 is undone while #2 gets the `#2 is not done` line, or whether the whole command changes nothing. The other multi-ID rules are all-or-nothing, so a reader could expect either.
- proposal: add a scenario "Undo of a done and a not-done task", with both output lines and the resulting `tq list`.

### F-10 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:46 vs openspec/specs/task-capture/spec.md:122
- evidence: "and SHALL NOT give its ID to a task added later." vs "greater than every ID previously assigned, including IDs of tasks that no longer exist."
- why: task-capture already defines that IDs are never reused, including the IDs of tasks that no longer exist. The new clause says it again in a second capability (it is also the third statement, with "Removed tasks stay recorded"), so a later change to the rule has to find and edit both. The scenario "A purged task's ID is not given again" is still a useful test.
- proposal: drop the clause from the requirement and keep the scenario as an example of the task-capture rule, or cite that rule ("IDs follow 'Task identifiers are never reused'").

Dismissed:
- Candidate "Unknown ID refused by undo" (task-completion delta:75), negative-only-outcome: the THEN gives a positive, checkable outcome ("prints an error saying there is no task #7"). Before `undo` exists, the command prints an unknown-command usage error instead, so the test fails for the right reason.

Known and accepted
- none: the list has no entries.

Widened to: nothing. The main-spec requirements read in full (task-list "Show the done tasks" and "Show the bin" for the preview format; task-capture "Task identifiers are never reused" for F-10) were read under the delta-reading rule because their headings overlap.

## Work record
- backlog: B-16, B-15, B-49, B-62
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 minor, F-05 minor, F-06 minor, F-07 minor, F-08 minor, F-09 minor, F-10 minor

## Decisions

- F-01: accepted, fixed in reopen-and-purge
- F-02: accepted, fixed in reopen-and-purge
- F-03: accepted, fixed in reopen-and-purge
- F-04: accepted, fixed in reopen-and-purge
- F-05: accepted, fixed in reopen-and-purge
- F-06: accepted, fixed in reopen-and-purge
- F-07: accepted, fixed in reopen-and-purge
- F-08: accepted, fixed in reopen-and-purge
- F-09: accepted, fixed in reopen-and-purge
- F-10: accepted, fixed in reopen-and-purge
