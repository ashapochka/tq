# Spec review: reopen-and-purge, 2026-11-29

- run: `[reopen-and-purge] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/reopen-and-purge/specs/task-completion/spec.md`, `openspec/changes/reopen-and-purge/specs/task-removal/spec.md`, `openspec/changes/reopen-and-purge/specs/program-help/spec.md`, `openspec/changes/reopen-and-purge/specs/failure-reporting/spec.md`, `openspec/changes/reopen-and-purge/specs/task-capture/spec.md`, `openspec/changes/reopen-and-purge/specs/task-priority/spec.md`, `openspec/specs/task-completion/spec.md`, `openspec/specs/task-removal/spec.md`, `openspec/specs/program-help/spec.md`, `openspec/specs/failure-reporting/spec.md`, `openspec/specs/task-capture/spec.md`, `openspec/specs/task-priority/spec.md`
- candidates: negative-only-outcome 4, implementation-term 0, terminology 0, sizes 6, archives-since-last-review 1

## Report

Scope: I read in full the six delta specs of `reopen-and-purge` (task-completion, task-removal, program-help, failure-reporting, task-capture, task-priority). I also read the Purpose and requirement headings of every main spec, plus the main-spec requirements that overlap with the deltas. Verdict: the deltas are mostly sound. Every MODIFIED block I compared keeps its existing scenarios, and the Purposes of task-completion and task-removal already describe `undo` and `purge`. The main defect is that three new usage-error scenarios for `undo` and `purge` already pass today, because tq refuses an unknown command with a usage error and exit status 2. The other findings are minor: an overlap with an existing dash-word rule, which streams the purge question uses, some missing boundary cases, and how much one spec now holds.

The script flagged four "Unknown ID refused" scenarios (task-completion:33, :209; task-removal:117, :127). I dismissed all four: each THEN names a specific message ("there is no task #7"), which is a positive outcome. For `tq undo 7` that message cannot appear before `undo` exists.

### F-01 vacuous-scenario | major | confidence high
- where: openspec/changes/reopen-and-purge/specs/task-completion/spec.md:235-244; openspec/changes/reopen-and-purge/specs/task-removal/spec.md:489-491
- evidence: "**WHEN** the user runs `tq undo milk` / **THEN** the command prints a usage error and exits with status 2"; "**WHEN** the user runs `tq undo` / **THEN** the command prints a usage error and exits with status 2"; "**WHEN** the user runs `tq purge --yes milk` / **THEN** the command prints a usage error and exits with status 2"
- why: before `undo` and `purge` exist, `tq undo milk`, `tq undo` and `tq purge --yes milk` are refused as unknown commands, with a usage error and status 2. The `tq list` checks ("No tasks.") hold too. So these three scenarios pass before the feature is built, and their tests cannot fail for the right reason (CLAUDE.md lesson). `No ID given to purge` shows the fix: it names an exact message.
- proposal: give each THEN something only the new command can print. For example, "a usage error naming `milk`" for the two "milk" scenarios, and for `tq undo` the exact missing-argument message (or "a usage error for `tq undo`" that names the command's own usage line).

### F-02 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-priority/spec.md:4 vs openspec/specs/task-capture/spec.md:441
- evidence: "SHALL refuse an `add` command whose priority is written attached to the short option, such as `-p3`, `-phigh`, `-p=high` or `-pp`, as a usage error with exit status 2 that says to write `--` before the title words" vs "Any other word that starts with a single dash and is not an option of `add` SHALL be a title word only after `--`; without it the system SHALL refuse the command with a usage error that also says to write `--` before the title"
- why: `-p3`, `-phigh`, `-p=high` and `-pp` are single-dash words that are not options of `add`. The task-capture requirement already defines how they are refused, with the same message. The two requirements now state one behavior in two capabilities, and a later edit to one can quietly contradict the other.
- proposal: state the new requirement as a case of task-capture's "Titles that start with a dash" ("a priority written attached to `-p` is such a word"), or move the scenario under that requirement. Keep only the added sentence "the priority is written after a space, as `-p high`" in task-priority.

### F-03 ambiguous-wording | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:266, 273-276
- evidence: "It SHALL first print the tasks it would erase as `list --bin` shows them and ask `Erase <n> task for good? [y/N]`"; "**AND** the command asks `Erase 1 task for good? [y/N]`"
- why: neither the requirement nor its scenarios say which stream gets the task list and the question. A test cannot decide whether the question must appear on standard output or standard error. "Reader goes away before purge asks" (failure-reporting:63-71) only makes sense if the list goes to standard output. "Purge without a terminal refused" ("prints nothing on standard output") relies on that too, without saying so.
- proposal: name the streams in the requirement, for example "prints the tasks on standard output and the question on standard error" (or whichever the design intends), and use those words in "Purge after confirming".

### F-04 ambiguous-wording | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:266 and :308
- evidence: "print the tasks it would erase as `list --bin` shows them"; "SHALL print the tasks of a `purge` command and its `erased` lines in the order the IDs were given, or for `--all` in the order `list --bin` shows them"
- why: "as `list --bin` shows them" in the first requirement can be read as the order as well as the line format. Read that way, it contradicts the second requirement for `tq purge 2 1`.
- proposal: write "in the line format of `list --bin`" in "Erase tasks from the bin for good", and leave order to "Purge keeps the order of its tasks".

### F-05 coverage-gap | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:308-314, 317, 391
- evidence: "SHALL print the tasks of a `purge` command and its `erased` lines in the order the IDs were given"; "given `--yes` (or `-y`)"; "The command line, the ID limit, unknown IDs and tasks not in the bin are checked before standard input is."
- why: three stated behaviors have no scenario:
  - the order of the listed tasks before the question: the only order scenario uses `--yes`, which lists nothing;
  - the `-y` short form;
  - checking "tasks not in the bin" before standard input: only the unknown-ID check has a scenario.
  A user can easily run `tq purge 2 1` at a terminal, `tq purge -y 1`, or `echo | tq purge 1` on an active task.
- proposal: add three scenarios:
  - `tq purge 2 1` at a terminal, answering `y`, where the list lines appear in the order #2, #1;
  - `tq purge -y 1`, which prints exactly `erased #1  buy milk`;
  - `tq purge 1` on an active task with standard input that is not a terminal, which prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1`.

### F-06 coverage-gap | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-completion/spec.md:207; openspec/changes/reopen-and-purge/specs/task-removal/spec.md:465
- evidence: "An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros." (both requirements)
- why: `done`, `rm` and `restore` each have "ID 0 is an unknown ID for ..." and "An ID of thousands of digits is an unknown ID for ..." scenarios. `undo` and `purge` state the same rule but have neither, so `tq undo 0` and `tq purge --yes 0` are not exercised.
- proposal: add "ID 0 is an unknown ID for undo/purge" and "An ID of thousands of digits is an unknown ID for undo/purge", following the rm/restore scenarios.

### F-07 ambiguous-wording | minor | confidence medium
- where: openspec/changes/reopen-and-purge/specs/task-completion/spec.md:167
- evidence: "The system SHALL treat an `undo` command for a task that is not done as a success that changes nothing: it says the task is not done and exits with status 0."
- why: the matching requirements for `done` (line 74) and `rm`/`restore` say "one line per task in the order given" for mixed commands. This one does not, yet its scenario "Undo of a done and a not-done task" expects a mixed result. The order of `undone #1  first` and `#2 is not done` is not contracted.
- proposal: append "In a command that names several tasks, each done task is undone and each task that is not done gets that line, one line per task in the order given." Then make the scenario's THEN say "and then the line".

### F-08 cohesion | minor | confidence low
- where: openspec/changes/reopen-and-purge/specs/task-removal/spec.md:265-531
- evidence: "### Requirement: Erase tasks from the bin for good"
- why: task-removal now does two jobs. One is moving tasks to and from the bin and keeping them there (rm, restore, the record). The other is erasing for good: purge's confirmation, terminal check, concurrency rules, `--all` and its own ID limit. Purge adds 10 of the delta's 16 requirements. The second job has its own failure modes, which makes the spec harder to scan.
- proposal: put the purge requirements (lines 265-531) in their own capability, for example `task-purge`. task-removal's Purpose would keep a pointer: "Only `purge` erases, from the bin and after a confirmation."

Known and accepted
- none: the accepted list has no entries.

Widened to:
- openspec/specs/task-list/spec.md "Show the bin" and "Done and removed tasks are not listed": the format and order that purge refers to as "as `list --bin` shows them" (F-04).
- openspec/specs/task-capture/spec.md "Titles that start with a dash" and "Options of add are written in full": overlap with the new task-priority requirement (F-02).
- openspec/specs/task-priority/spec.md "Reject an invalid priority": the same question.
- openspec/specs/task-completion/spec.md lines 1-114 and openspec/specs/task-removal/spec.md lines 1-100: checking that the MODIFIED blocks keep every existing scenario.

## Work record
- backlog: B-16, B-15, B-49, B-62, B-52
- tasks: none
- findings: F-01 major, F-02 minor, F-03 minor, F-04 minor, F-05 minor, F-06 minor, F-07 minor, F-08 minor

## Decisions

- F-01: accepted, fixed in reopen-and-purge
- F-02: accepted, fixed in reopen-and-purge
- F-03: accepted, fixed in reopen-and-purge
- F-04: accepted, fixed in reopen-and-purge
- F-05: accepted, fixed in reopen-and-purge
- F-06: accepted, fixed in reopen-and-purge
- F-07: accepted, fixed in reopen-and-purge
- F-08: accepted, fixed in reopen-and-purge
