# task-reminders Specification

## Purpose

Tells a user, while they work in a terminal, that a task has come due: `tq watch` checks until stopped and `tq watch --once` checks once from a shell prompt, each active task with a due time is reminded once for each due time it is given, at or after that time, a Windows notification can join the terminal line, and a database the check cannot use is reported as every command reports it, except that a busy one is skipped.

## Requirements

### Requirement: Watch reminds each task when it comes due
The system SHALL provide a `watch` command that runs until the user presses Ctrl-C, which stops it with exit status 0. When it starts, it SHALL print `Watching for due tasks every 30 seconds. Press Ctrl-C to stop.` on standard error. It SHALL check for due tasks when it starts and then every 30 seconds, and each check SHALL print one reminder line on standard output per task that has come due.

#### Scenario: Watch reminds a task when it comes due
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 16:59:50
- **AND** the user has added `tq add call mom --due today 17:00`
- **WHEN** the user runs `tq watch` for 40 seconds and then presses Ctrl-C
- **THEN** standard output holds exactly the line `due #1  call mom  (Tue 24 Nov 17:00)`
- **AND** the command exits with status 0

#### Scenario: Watch reminds a task added while it runs
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 16:59:00
- **AND** the user will run `tq add call mom --due today 17:00` in another terminal at 16:59:30
- **WHEN** the user runs `tq watch` for 2 minutes and then presses Ctrl-C
- **THEN** standard output holds exactly the line `due #1  call mom  (Tue 24 Nov 17:00)`
- **AND** the command exits with status 0

#### Scenario: Watch does not remind a task done before it came due
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 16:59:00
- **AND** the user has added `tq add call mom --due today 17:00`, then `tq add pay rent --due today 17:00`
- **AND** the user will run `tq done 1` in another terminal at 16:59:30
- **WHEN** the user runs `tq watch` for 2 minutes and then presses Ctrl-C
- **THEN** standard output holds exactly the line `due #2  pay rent  (Tue 24 Nov 17:00)`
- **AND** the command exits with status 0

#### Scenario: Watch says how to stop it
- **WHEN** the user runs `tq watch` for 1 minute and then presses Ctrl-C
- **THEN** standard error holds the line `Watching for due tasks every 30 seconds. Press Ctrl-C to stop.`
- **AND** the command exits with status 0

### Requirement: A reminder names the task and its due time
The system SHALL write a reminder as `due #<id>  <title>  (<due time>)`, with `  [high]` or `  [low]` after the title for a task whose priority is not medium, and the due time written as `tq list` writes it, without the ` (overdue)` mark.

#### Scenario: A reminder shows a priority that is not medium
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 16:59:50
- **AND** the user has added `tq add pay rent -p high --due today 17:00`, then `tq add water plants -p low --due today 17:00`
- **WHEN** the user runs `tq watch` for 1 minute and then presses Ctrl-C
- **THEN** the command prints the line `due #1  pay rent  [high]  (Tue 24 Nov 17:00)` and then the line `due #2  water plants  [low]  (Tue 24 Nov 17:00)`

### Requirement: Each task is reminded once
The system SHALL remind each task once at most for each due time it is given ("A rescheduled task is reminded at its new due time"), whichever `watch` command or check reminds it. A check SHALL remind every task that came due at or before the time of the check and was not reminded yet, the earliest due time first and, for equal due times, the lowest ID first. When two checks run at the same time, each task SHALL be reminded by only one of them.

#### Scenario: A reminded task is not reminded again
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq watch --once`
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0
- **AND** the first `tq watch --once` printed the line `due #1  call mom  (Tue 24 Nov 09:00)`

#### Scenario: Overdue tasks are reminded at the first check, earliest first
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 10:00`, then `tq add pay rent --due today 09:00`
- **AND** the local time is now 11:00
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints the line `due #2  pay rent  (Tue 24 Nov 09:00)` and then the line `due #1  call mom  (Tue 24 Nov 10:00)`

#### Scenario: Tasks due at the same time are reminded lowest ID first
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`, then `tq add pay rent --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)` and then the line `due #2  pay rent  (Tue 24 Nov 09:00)`

#### Scenario: Two checks at the same time remind a task once
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** two `tq watch --once` commands start before either has finished
- **THEN** the task's `due` line appears in the output of exactly one of them
- **AND** both commands exit with status 0

#### Scenario: Reminded at exactly its due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 09:00
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)`
- **AND** the command exits with status 0

### Requirement: Only active tasks with a due time are reminded
The system SHALL remind only tasks that have a due time and are neither done nor in the bin. A task that comes back to the list after its due time, and was not reminded before, SHALL be reminded at the next check; one that was reminded before SHALL NOT be reminded again.

#### Scenario: A task undone after its reminder is not reminded again
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`, then `tq add pay rent --due today 09:30`
- **AND** the local time is now 10:00
- **AND** the user has run `tq watch --once`
- **AND** the user has run `tq done 1` and `tq undo 1`
- **AND** the user has run `tq rm 2` and `tq restore 2`
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0
- **AND** `tq list` prints the line `#1  -  Tue 24 Nov 09:00 (overdue)  call mom`

#### Scenario: Done, removed and undated tasks are not reminded
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first --due today 09:00`, then `tq add second --due today 09:00`, then `tq add third`, then `tq add fourth --due today 09:00`
- **AND** the user has run `tq done 1` and `tq rm 2`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output holds exactly the line `due #4  fourth  (Tue 24 Nov 09:00)`

#### Scenario: A task restored after its due time is reminded
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the user has run `tq rm 1`
- **AND** the local time is now 10:00
- **AND** the user has run `tq watch --once`
- **AND** the user has run `tq restore 1`
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output holds exactly the line `due #1  call mom  (Tue 24 Nov 09:00)`

### Requirement: One quick check for a shell prompt
The system SHALL run one check and exit with status 0 when it is run as `tq watch --once`, printing the reminders of that check and nothing else: no line on standard error when nothing is due. When the data location or the task database does not exist, `tq watch --once` SHALL create neither, print nothing and exit with status 0. When another program keeps the task database locked, it SHALL print nothing, remind no task, and exit with status 0 within one second; a later check reminds the tasks.

#### Scenario: A quick check with nothing due prints nothing
- **GIVEN** the user has added `tq add call mom`
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** standard error is empty
- **AND** the command exits with status 0

#### Scenario: A quick check creates no database
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs `tq watch --once`
- **THEN** the command exits with status 0
- **AND** standard output is empty
- **AND** standard error is empty
- **AND** the data location still does not exist

#### Scenario: A quick check creates no task database in an existing data location
- **GIVEN** the data location exists and holds no task database
- **WHEN** the user runs `tq watch --once`
- **THEN** the command exits with status 0
- **AND** standard output and standard error are empty
- **AND** the data location still holds no task database

#### Scenario: A quick check on a busy database does not wait
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **AND** another program holds a write lock on the task database
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0 within one second
- **AND** after the lock is released, `tq watch --once` prints the line `due #1  call mom  (Tue 24 Nov 09:00)`

### Requirement: Watch skips a check while the database is busy
The system SHALL skip a `watch` check, without a message, when another program keeps the task database locked, and SHALL go on checking; a task the skipped check would have reminded is reminded by the next check that can use the database.

#### Scenario: Watch reminds after the database was busy
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 08:59:50
- **AND** another program will hold a write lock on the task database from 09:00:00 to 09:00:40
- **WHEN** the user runs `tq watch` for 2 minutes and then presses Ctrl-C
- **THEN** standard output holds exactly the line `due #1  call mom  (Tue 24 Nov 09:00)`
- **AND** standard error holds the line `Watching for due tasks every 30 seconds. Press Ctrl-C to stop.` and no other text
- **AND** the command exits with status 0

### Requirement: Watch can show a Windows notification
The system SHALL, when `watch` is given `--toast`, also show one Windows notification for each check that reminds at least one task, through Windows PowerShell (`powershell.exe`). The notification's title SHALL be `tq: 1 task due`, or `tq: <n> tasks due` for more than one, and its text one line `#<id>  <title>` per task, in the order of the check's `due` lines. A title SHALL reach the notification exactly as stored. The `due` lines SHALL still be printed.

#### Scenario: Watch shows a Windows notification for a due task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **AND** Windows PowerShell can show notifications
- **WHEN** the user runs `tq watch --once --toast`
- **THEN** a Windows notification is shown with the title `tq: 1 task due` and the text `#1  call mom`
- **AND** the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)`
- **AND** the command exits with status 0

#### Scenario: One notification names every task of a check
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 10:00`, then `tq add pay rent --due today 09:00`
- **AND** the local time is now 11:00
- **AND** Windows PowerShell can show notifications
- **WHEN** the user runs `tq watch --once --toast`
- **THEN** exactly one Windows notification is shown, with the title `tq: 2 tasks due` and the text lines `#2  pay rent` and `#1  call mom`

#### Scenario: A title reaches the notification as written
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add 'it'"'"'s "$(date)" & <b>' --due today 09:00`
- **AND** the local time is now 10:00
- **AND** Windows PowerShell can show notifications
- **WHEN** the user runs `tq watch --once --toast`
- **THEN** a Windows notification is shown with the text `#1  it's "$(date)" & <b>`

#### Scenario: No notification when nothing is due
- **GIVEN** the user has added `tq add call mom`
- **AND** Windows PowerShell can show notifications
- **WHEN** the user runs `tq watch --once --toast`
- **THEN** no Windows notification is shown
- **AND** the command exits with status 0

### Requirement: Watch goes on when a notification fails
The system SHALL, when a notification cannot be shown, print `tq watch: could not show a Windows notification (<reason>); reminders still print here.` on standard error, once per run of `watch`, and go on checking and printing.

#### Scenario: Watch goes on when a notification cannot be shown
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`, then `tq add pay rent --due today 10:00`
- **AND** `powershell.exe` cannot be found
- **AND** the local time is now 09:30
- **WHEN** the user runs `tq watch --toast` for 1 hour and then presses Ctrl-C
- **THEN** standard output holds the line `due #1  call mom  (Tue 24 Nov 09:00)` and then the line `due #2  pay rent  (Tue 24 Nov 10:00)`
- **AND** standard error holds the line `tq watch: could not show a Windows notification (powershell.exe was not found); reminders still print here.` exactly once
- **AND** the command exits with status 0

#### Scenario: A quick check says when PowerShell fails
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **AND** Windows PowerShell ends with status 1 when it is asked to show a notification
- **WHEN** the user runs `tq watch --once --toast`
- **THEN** the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)`
- **AND** standard error holds exactly the line `tq watch: could not show a Windows notification (powershell.exe ended with status 1); reminders still print here.`
- **AND** the command exits with status 0

### Requirement: Watch's command line
The system SHALL accept only the options `--once` and `--toast` after `watch`, in any order and written in full, besides `--help` as program-help says; any other word, an abbreviation of an option included, SHALL be a usage error with exit status 2. `tq watch --help` SHALL list both options. A task database that `watch` cannot use, other than a busy one, SHALL be reported as every command reports it, with exit status 1, and before `watch` prints its start line.

#### Scenario: Watch takes no other words
- **WHEN** the user runs `tq watch 3`
- **THEN** standard error starts with `usage: tq watch`
- **AND** the command exits with status 2

#### Scenario: Watch refuses an abbreviated option
- **WHEN** the user runs `tq watch --onc`
- **THEN** standard error ends with the line `tq watch: error: unrecognized arguments: --onc`
- **AND** the command exits with status 2
- **AND** standard output is empty

#### Scenario: Watch help names its options
- **WHEN** the user runs `tq watch --help`
- **THEN** the options it lists include `--once` and `--toast`
- **AND** the command exits with status 0

#### Scenario: Watch reports a database it cannot use
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
- **AND** the command exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Watch reports a damaged database before it starts
- **GIVEN** the task database holds 200 tasks
- **AND** the beginning of the file is intact, but the part of the file that holds the tasks is overwritten with other bytes, so that `tq list` must read the damaged part
- **WHEN** the user runs `tq watch` for 1 minute and then presses Ctrl-C
- **THEN** standard error is one line, starting `tq: The task database `
- **AND** the command exits with status 1

### Requirement: A rescheduled task is reminded at its new due time
The system SHALL treat a task given a new due time with `--due` (task-rescheduling, "Reschedule tasks with --due") as not reminded, so that it is reminded once when its new due time comes, even if it was reminded before. A task whose due time is removed is not reminded.

#### Scenario: A rescheduled task is reminded again
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq watch --once`, then `tq 1 --due today 11:00`
- **AND** the local time is now 11:30
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints the line `due #1  call mom  (Tue 24 Nov 11:00)`
- **AND** the first `tq watch --once` printed the line `due #1  call mom  (Tue 24 Nov 09:00)`

#### Scenario: A rescheduled task is not reminded before its new due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the user has run `tq 1 --due today 11:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0
- **AND** `tq list` prints the line `#1  -  Tue 24 Nov 11:00  call mom`

#### Scenario: A task whose due time was removed is not reminded
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq 1 --due none`
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0
- **AND** `tq list` prints the line `#1  -  -  call mom`

### Requirement: A watch cut off by a closed pipe has counted its reminders
When the program reading the output of `watch` goes away, the system SHALL count every task of the check it was printing as reminded and end quietly with exit status 141, writing nothing to standard error but the start line a running `watch` printed when it started (`watch --once` prints none). A running `watch` finds that the reader is gone only when it next writes: it ends at its next reminder.

#### Scenario: Reader of watch output goes away
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** a second `tq watch --once` exits with status 0 and prints nothing

#### Scenario: Reader goes away from a check of two tasks
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the user has added `tq add pay rent --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once` and the program reading its output has already closed the pipe
- **THEN** the command exits with status 141
- **AND** a second `tq watch --once` exits with status 0 and prints nothing

#### Scenario: Reader of a running watch goes away
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the user has added `tq add pay rent --due today 09:01`
- **AND** the local time is now 08:59
- **WHEN** the user runs `tq watch` and the program reading its output closes the pipe after the first reminder line
- **THEN** the command exits with status 141 at the 09:01 check, its next reminder
- **AND** standard error holds only the line `Watching for due tasks every 30 seconds. Press Ctrl-C to stop.`
- **AND** a second `tq watch --once` exits with status 0 and prints nothing
