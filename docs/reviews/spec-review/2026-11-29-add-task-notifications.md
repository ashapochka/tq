# Spec review: add-task-notifications, 2026-11-29

- run: `[add-task-notifications] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/add-task-notifications/specs/task-reminders/spec.md`, `openspec/changes/add-task-notifications/specs/program-help/spec.md`, `openspec/specs/program-help/spec.md`
- candidates: negative-only-outcome 0, implementation-term 0, terminology 0, sizes 2, archives-since-last-review 1

## Report

Scope: the delta specs of add-task-notifications, which are `openspec/changes/add-task-notifications/specs/task-reminders/spec.md` (new, 8 requirements, 21 scenarios) and `openspec/changes/add-task-notifications/specs/program-help/spec.md` (one modified requirement). I checked them against the main specs' Purposes and requirement headings, and read the overlapping main-spec requirements in full.

Verdict: the program-help delta is clean. It keeps its scenario name, and the Purpose still fits. task-reminders is mostly well written and concrete, but it has two major problems:
- It contradicts failure-reporting on what happens when the database is busy.
- Its scenarios never add or finish a task while `watch` is running. That is the main way people will use it, so an implementation that reads the tasks once at start would pass every scenario.

The rest are minor wording and coverage points. The candidate script reported nothing. "holds exactly the line" is a phrase the project already uses everywhere (task-completion, task-removal, task-purge), so I did not report it.

### F-01 overlap-or-contradiction | major | confidence high
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:94, :182; openspec/specs/failure-reporting/spec.md:10, :31-35
- evidence: task-reminders: "When another program keeps the task database locked, `tq watch --once` SHALL print nothing, remind no task, and exit with status 0 within one second" and "A task database that `watch` cannot use SHALL be reported as every command reports it, with exit status 1". failure-reporting: "The system SHALL report a failure to create, open, read or write the data location or the task database as one line on standard error that starts with `tq: ` ... SHALL exit with a non-zero status", with the scenario "Database busy for too long".
- why: A locked database is a failure to read or write the task database under failure-reporting, and failure-reporting's Purpose says `tq` "ends with one clear line on standard error and a non-zero exit status". The delta does not modify failure-reporting, so after archive two specs disagree about `tq watch --once` on a locked database. The two task-reminders requirements also clash with each other: a locked database is arguably one that `watch` "cannot use", which would mean exit 1 rather than a silent exit 0.
- proposal: Add a MODIFIED delta for failure-reporting's "Storage failures are reported in one line" that excepts `watch` when the database is busy, and point to task-reminders. In "Watch's command line", write "A task database that `watch` cannot use, other than one that is busy, SHALL be reported ...".

### F-02 coverage-gap | major | confidence high
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:4-17, :121-133
- evidence: "It SHALL check for due tasks when it starts and then every 30 seconds". Every running-watch scenario sets things up in the GIVEN before the WHEN, for example "the user has added `tq add call mom --due today 17:00`" followed by "**WHEN** the user runs `tq watch` for 2 minutes".
- why: The usual case is to leave `tq watch` running in one terminal and add, finish or remove tasks in another. No scenario adds a task after `watch` starts, or finishes or removes one before it comes due. An implementation that reads the due tasks once at start and sets timers would pass every scenario, and it would never remind a task added later (or would remind one finished in the meantime). Also, nothing covers starting the continuous `tq watch` before any database exists. Only `--once` has "A quick check creates no database".
- proposal: Add a scenario. GIVEN 16:59:00, `tq watch` running, and `tq add call mom --due today 17:00` run at 16:59:30 in another terminal. THEN stdout holds exactly the `due #1 ...` line. Add a second scenario where `tq done 1` is run before 17:00, and stdout is empty while stderr holds the start line. Optionally add a third where `tq watch` starts with no data location and then picks up a task added later.

### F-03 coverage-gap | major | confidence medium
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:30; openspec/specs/failure-reporting/spec.md:39
- evidence: "The system SHALL remind each task once at most". failure-reporting: "An `add`, `done`, `undo`, `rm`, `restore` or `purge` command whose output is cut off this way has still applied its change to every task it names."
- why: `watch` marks tasks as reminded and writes the reminders to stdout. If the reader of the output goes away (for example `tq watch | head -1`, or a prompt hook whose pipe closes), neither spec says whether a reminder that was never delivered still counts as reminded. If it counts, it is lost for good, because "Each task is reminded once" stops any later check. failure-reporting's list of commands does not include `watch`.
- proposal: State the rule, for example "a task whose reminder could not be written is reminded again at the next check" or "is counted as reminded". Add a scenario, such as "Reader of watch output goes away" (exit 141, nothing on stderr, plus what the next `tq watch --once` prints). Add `watch` to failure-reporting's list through a delta if that is the chosen rule.

### F-04 ambiguous-wording | major | confidence medium
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:138-162
- evidence: "**THEN** a Windows notification is shown with the title `tq: 1 task due` and the text `#1  call mom`"; the only GIVEN steps are the date, the time and the added task.
- why: The THEN depends on the environment: Windows PowerShell must be reachable (WSL with interop) and must be able to show a notification. The GIVEN does not set this up, so on a plain Linux machine or in CI the outcome is false. That breaks `spec-writing`: "the GIVEN must set that environment". The scenario at :170 sets the opposite case ("`powershell.exe` cannot be found"), which shows the setup matters.
- proposal: Add "**AND** Windows PowerShell can show notifications" (or similar) to the GIVEN of the four scenarios that show a notification, at :138, :148, :156 and :164.

### F-05 ambiguous-wording | minor | confidence high
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:20
- evidence: "the due time written as `tq list` writes it"; task-list's "Mark overdue tasks": "The system SHALL follow the due time of a task with ` (overdue)` when that time is now or earlier"
- why: Every reminded task is due now or earlier, so writing the time "as `tq list` writes it" would add ` (overdue)`. The scenarios show `(Tue 24 Nov 09:00)` at 10:00 with no mark. A test written from the requirement text would disagree with the scenarios.
- proposal: Write "the due time written as `tq list` writes it, without the ` (overdue)` mark". Alternatively, point to task-list's "Show due times in local time".

### F-06 ambiguous-wording | minor | confidence high
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:182, :189-192
- evidence: "The system SHALL accept only the options `--once` and `--toast` after `watch`, in any order; any other word SHALL be a usage error with exit status 2. `tq watch --help` SHALL list both options."
- why: Read literally, `--help` is "any other word" and so a usage error with exit 2. The scenario "Watch help names its options" expects exit 0.
- proposal: "SHALL accept only the options `--once`, `--toast` and `--help` ...".

### F-07 ambiguous-wording | minor | confidence medium
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:136, :170-178
- evidence: requirement: "The `due` lines SHALL still be printed."; scenario: "standard error holds the line `tq watch: could not show a Windows notification (powershell.exe was not found); reminders still print here.` exactly once"
- why: The warning, the fact that it is printed only once per run, and the exit status when a notification fails appear only in the scenario. The requirement has no SHALL for them. It also covers only the cause where `powershell.exe` is not found. A user can hit PowerShell being found but failing (broken interop, or notifications blocked), and nothing says what is printed then. `--once --toast` with PowerShell missing, a likely shell-prompt setup, is also not exercised.
- proposal: Add a sentence to the requirement: "When a notification cannot be shown, `watch` SHALL print one `tq watch: could not show a Windows notification (<reason>); reminders still print here.` line on standard error, once per run, and go on". Add a scenario for PowerShell that runs but fails.

### F-08 ambiguous-wording | minor | confidence medium
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:51-55
- evidence: "**GIVEN** the user has a task that is due and was not reminded" / "**WHEN** two `tq watch --once` commands run at the same time"
- why: Unlike its siblings, the GIVEN gives no concrete date, time, task or title. "At the same time" does not say what a test must set up, for example both started before either finishes.
- proposal: Use the concrete GIVEN from :33-36. Write the WHEN as "two `tq watch --once` commands start before either has finished".

### F-09 coverage-gap | minor | confidence medium
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:4, :6-12
- evidence: "It SHALL check for due tasks when it starts and then every 30 seconds"; scenario: "the local time is now 16:59:50" ... "runs `tq watch` for 2 minutes"
- why: A two-minute run would also pass with a check every 60 or 90 seconds, so no scenario tests the 30-second interval or "when it comes due".
- proposal: Run for 40 seconds from 16:59:50 (checks at 16:59:50 and 17:00:20), or assert that the line appears no later than 17:00:30.

### F-10 coverage-gap | minor | confidence medium
- where: openspec/changes/add-task-notifications/specs/task-reminders/spec.md:20, :30
- evidence: "with `  [high]` or `  [low]` after the title"; "and, for equal due times, the lowest ID first"
- why: Only `[high]` has a scenario. Nothing exercises `[low]` or the tie-break on equal due times, both of which a user can easily hit (two tasks due at 09:00).
- proposal: Add `tq add water plants -p low --due today 17:00` to the priority scenario. Add a scenario with two tasks due at 09:00, added in the order #1 then #2, expecting #1 first.

Known and accepted: the list has no entries, so nothing was skipped.

Widened to:
- openspec/specs/failure-reporting/spec.md, in full: the busy-database and closed-pipe requirements overlap watch's behaviour (F-01, F-03).
- openspec/specs/task-list/spec.md lines 9-112: the reminder format points to how `tq list` writes due times (F-05).
- Searched openspec/specs/ for "holds exactly": to check whether the phrase is an established idiom (it is, so not reported).

## Work record
- backlog: B-70, B-07
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 minor, F-06 minor, F-07 minor, F-08 minor, F-09 minor, F-10 minor

## Decisions

- F-01: accepted, fixed in add-task-notifications
- F-02: accepted, fixed in add-task-notifications
- F-03: accepted, fixed in add-task-notifications
- F-04: accepted, fixed in add-task-notifications
- F-05: accepted, fixed in add-task-notifications
- F-06: accepted, fixed in add-task-notifications
- F-07: accepted, fixed in add-task-notifications
- F-08: accepted, fixed in add-task-notifications
- F-09: accepted, fixed in add-task-notifications
- F-10: accepted, fixed in add-task-notifications
