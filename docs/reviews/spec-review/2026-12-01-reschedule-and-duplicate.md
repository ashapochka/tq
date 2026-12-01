# Spec review: reschedule-and-duplicate, 2026-12-01

- run: `[reschedule-and-duplicate] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/reschedule-and-duplicate/specs/task-by-id/spec.md`, `openspec/changes/reschedule-and-duplicate/specs/task-duplication/spec.md`, `openspec/changes/reschedule-and-duplicate/specs/program-help/spec.md`, `openspec/changes/reschedule-and-duplicate/specs/task-reminders/spec.md`, `openspec/specs/program-help/spec.md`, `openspec/specs/task-reminders/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 4, archives-since-last-review 1

## Report

I reviewed the four delta specs of `reschedule-and-duplicate` in full: task-by-id (new), task-duplication (new), and the program-help and task-reminders deltas against their main specs. I also read the Purpose and requirement headings of every main spec, and in full the main-spec requirements the deltas point to: task-capture (add's `--due` reading, the "example of a time" hint, the repeated `--due`), task-completion (refusals, the 1000-ID limit, "One hint names every task in the bin") and task-list (overdue mark, done view, bin view).

The deltas are mostly well formed and testable. But I found 3 major and 8 minor problems:
- Some commands are written in a form a real shell reads differently.
- The "same messages as add" wording disagrees with the scenarios that follow it.
- Two of the requirement's own claims (the copy is active, nothing is stored on a refusal) are not really checked by any scenario.
- A stated overdue rule is never exercised.

The candidate script reported nothing for negative-only outcomes, implementation terms or terminology. That matches what I read.

### F-01 ambiguous-wording | major | confidence high
- where: openspec/changes/reschedule-and-duplicate/specs/task-by-id/spec.md:10, openspec/changes/reschedule-and-duplicate/specs/task-duplication/spec.md:58
- evidence: "**WHEN** the user runs each of `tq 1` and `tq #1`" and "**WHEN** the user runs `tq dup #1`"
- why: In bash, an unquoted word that starts with `#` begins a comment. Typed at a real prompt, `tq #1` runs `tq` with no arguments (help on standard error, status 2), and `tq dup #1` runs `tq dup` (usage error, status 2). The THEN holds only in a test that passes the arguments as a list, not on a real machine. The main spec quotes it correctly (task-completion: "`tq done "#1"`"). Both requirements also say the ID is "written `3` or `#3`" without saying the hash form must be quoted, and the reschedule and dup error hints would face the same question.
- proposal: Write `tq "#1"` and `tq dup "#1"` in both scenarios, as task-completion's "Done with the hash form" does.

### F-02 coverage-gap | major | confidence high
- where: openspec/changes/reschedule-and-duplicate/specs/task-duplication/spec.md:4, :15-22, :24-31
- evidence: "adds a new active task with the same title and priority as that task, whether that task is active, done or in the bin"
- why: "Duplicate a done task" and "Duplicate a task in the bin" check only the `added #2 ...` line and that #1 is unchanged. Neither checks that the copy is active. Suppose the code copies the done or removed state along with the title. Both scenarios still pass, because the confirmation line is the same.
- proposal: Add to each scenario: "**AND** `tq list` prints the line `#2  -  Wed 25 Nov 08:00  water plants`" (done case) and "**AND** `tq list` prints the line `#2  -  -  water plants`" (bin case).
- mutation: the dup command copies the source task's done and bin state to the new task | "Duplicate a done task" and "Duplicate a task in the bin" are expected to fail but would pass

### F-03 coverage-gap | major | confidence high
- where: openspec/changes/reschedule-and-duplicate/specs/task-by-id/spec.md:41, :43-49
- evidence: "` (overdue)` SHALL be shown only for an active task."
- why: The only done and in-bin scenario sets task #3 due at 09:00 and shows it at 08:00, so no non-active task in any scenario has a past due time. The obvious implementation reuses the list's overdue mark and would print `09:00 (overdue) (done)`. No scenario would catch it. A user who looks at a task they finished after its due time hits this case.
- proposal: Add a scenario: a task added `--due today 09:00` at 08:00, done at 10:00, then `tq 1` prints `#1  -  Tue 24 Nov 09:00 (done)  stand-up`.
- mutation: the overdue mark is applied regardless of the task's state | a scenario that shows a done task past its due time is expected to fail, and none exists

### F-04 overlap-or-contradiction | minor | confidence high
- where: openspec/changes/reschedule-and-duplicate/specs/task-by-id/spec.md:92 and :123, openspec/changes/reschedule-and-duplicate/specs/task-duplication/spec.md:52 and :81
- evidence: "read the due time of the task ID form as `add` reads its `--due` option, with the same refusals and messages" vs "`tq: Today at 09:00 has already passed. Give a time, for example: tq 1 --due today 17:00.`"; and "with the same refusals and messages" vs "`... for example: tq dup 1 --due today 17:00.`"
- why: add's message for this refusal is, by its own requirement, "a whole add command" (task-capture, "The example of a time is a whole add command"). So "the same messages" contradicts both scenarios. The requirements also never say how the example writes the IDs: given as `#1`, which would start a shell comment (F-01), given as several IDs (`tq 1 2 --due today`), or with leading zeros. A test author has nothing to decide these cases from. due-preview states its exception explicitly ("except for the hints about the command line").
- proposal: In both requirements, state the exception and the form, for example: "except that the example of a time is written as the same command: `tq`, the IDs as given without `#`, `--due`, the due words and `17:00`" (and `tq dup <id> --due ...` for dup).

### F-05 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/reschedule-and-duplicate/specs/task-by-id/spec.md:60 and :92, openspec/changes/reschedule-and-duplicate/specs/task-duplication/spec.md:52
- evidence: "All words after `--due` are the due time." vs "read as `add` reads its `--due` option" (and, for add, task-capture: "The system SHALL use the value of the last `--due` option when `add` is given more than one")
- why: Take `tq 1 --due blah --due +1h` or `tq dup 1 --due blah --due +1h`. "As add reads it" means the last value wins and the command succeeds. "All words after `--due`" makes the value `blah --due +1h`, which is refused. `tq 1 --due today --help` has the same problem against program-help's "Every command, the task ID form included, SHALL accept `--help` ... whatever its own requirements say".
- proposal: Say which rule wins, for example: "All words after the last `--due`, except `--help` and `-h`, are the due time". Add one scenario with a repeated `--due`.

### F-06 coverage-gap | minor | confidence high
- where: openspec/changes/reschedule-and-duplicate/specs/task-duplication/spec.md:43, :68, :74
- evidence: "**AND** `tq list` prints the line `#1  -  -  buy milk`"
- why: The requirement says the system "SHALL store nothing on a refusal". "Prints the line" is also true when a copy #2 was stored next to #1, so these checks pass even if a wrongly stored copy appears. The rule is not really tested for the dup refusals (`tq dup 1 2`, `tq dup x`, past time, unrecognized time). "Dup to a day whose default time has passed" (line 76) has no stored-state check at all.
- proposal: Write "**AND** `tq list` prints exactly the line `#1  -  -  buy milk`" (the main specs use "holds exactly the line"). Add the same check to "Dup to a day whose default time has passed".
- mutation: dup stores the copy before it reads the due value | "Dup to a time that has passed refused" is expected to fail but would pass

### F-07 coverage-gap | minor | confidence high
- where: openspec/changes/reschedule-and-duplicate/specs/task-by-id/spec.md:153
- evidence: "The system SHALL refuse a task ID form command that names more than 1000 task IDs"
- why: Only the limit plus one is tested. If the code refuses at 1000 instead of above it, every scenario still passes. done and undo each have "Exactly 1000 IDs accepted" for this boundary, and the ID form, which shows tasks by ID, is where a user might paste many IDs.
- proposal: Add "Exactly 1000 IDs accepted by the ID form": 1000 active tasks, `tq` with the IDs 1 to 1000 prints 1000 lines and exits with status 0.

### F-08 ambiguous-wording | minor | confidence medium
- where: openspec/changes/reschedule-and-duplicate/specs/task-by-id/spec.md:127
- evidence: "or for several, `tq: Tasks #1 and #2 are done; put them back on the list first with: tq undo 1 2`, naming them in the order given."
- why: Only the two-task form is given. A test cannot decide the line for three done tasks: `#1, #2 and #3`, as the bin hint does, or `#1 and #2 and #3`. The requirement also does not say which error comes first when a command names an unknown task together with a done or in-bin task (`tq 7 2 --due +1h` with #2 done), or when several tasks are in the bin. "As `done` does" points to task-completion's "One hint names every task in the bin", which by its own text applies only "When `done` or `undo` refuses".
- proposal: Give the three-or-more form as the bin hint does. State the order: unknown ID first, then the bin, then done. Add a scenario with an unknown ID and a done task together.

### F-09 coverage-gap | minor | confidence medium
- where: openspec/changes/reschedule-and-duplicate/specs/task-duplication/spec.md:4, :39-43
- evidence: "The system SHALL provide a `dup` command that takes one task ID" and "**WHEN** the user runs each of `tq dup`, `tq dup 1 2`, `tq dup x` and `tq dup 1 --due`"
- why: The requirement never says which options `dup` accepts. A user who wants the copy with a different priority will likely try `tq dup 1 -p low`. Nothing says whether that is refused (status 2) or applied. The watch spec states this kind of rule explicitly ("SHALL accept only the options ...").
- proposal: Add "`dup` accepts only `--due`, besides `--help` as program-help says; any other word is a usage error", and add `tq dup 1 -p low` to the "Dup command line refused" scenario.

### F-10 cohesion | minor | confidence medium
- where: openspec/changes/reschedule-and-duplicate/specs/task-by-id/spec.md:3, :59
- evidence: "### Requirement: Show tasks by ID" and "### Requirement: Reschedule tasks with --due"
- why: The capability is named after a command-line syntax and does two jobs. One is showing tasks, a read-only view next to task-list. The other is changing a due time, a write that reuses add's due reading and affects reminders. Someone looking for how a due time is changed will not look in "task-by-id". task-reminders already has to cite "(task-by-id, "Reschedule tasks with --due")".
- proposal: Possible boundary: keep the ID form's parsing, help, 1000-ID limit and show behavior (requirements 1, 2 and 6) in task-by-id, or rename it task-show. Move requirements 3 to 5 into a `task-reschedule` capability that refers to the ID form.

### F-11 stale-purpose | minor | confidence medium
- where: openspec/specs/task-reminders/spec.md:5
- evidence: "each active task with a due time is reminded once at or after that time"
- why: The modified requirement now reads "once at most for each due time it is given", and the added one reminds a rescheduled task again. After this change the Purpose describes the old rule. A delta cannot change the Purpose, so it will stay stale after archive unless someone edits it.
- proposal: After archive, change it to "each active task with a due time is reminded once for each due time it is given, at or after that time".

## Known and accepted
The accepted list (/home/asher/prj/openspectest/openspec/spec-review-accepted.md) has no entries, so I skipped nothing.

Widened to: nothing

## Work record
- backlog: B-95
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 minor, F-05 minor, F-06 minor, F-07 minor, F-08 minor, F-09 minor, F-10 minor, F-11 minor

## Decisions

- F-01: accepted, fixed in reschedule-and-duplicate
- F-02: accepted, fixed in reschedule-and-duplicate
- F-03: accepted, fixed in reschedule-and-duplicate
- F-04: accepted, fixed in reschedule-and-duplicate
- F-05: accepted, fixed in reschedule-and-duplicate
- F-06: accepted, fixed in reschedule-and-duplicate
- F-07: accepted, fixed in reschedule-and-duplicate
- F-08: accepted, fixed in reschedule-and-duplicate
- F-09: accepted, fixed in reschedule-and-duplicate
- F-10: accepted, fixed in reschedule-and-duplicate
- F-11: accepted, fixed in reschedule-and-duplicate (task 3.1, at archive)
