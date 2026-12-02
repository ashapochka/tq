# task-removal Specification

## Purpose

Lets a user take tasks off the active list without losing them: a removed task goes to a bin where it can be reviewed or restored, so removing needs no confirmation and the active list stays uncluttered. Only `purge` erases, from the bin, after a confirmation unless `--yes` is given.

## Requirements

### Requirement: Remove tasks to the bin
The system SHALL provide an `rm` command that takes one or more task IDs, written `3` or `#3`, moves each of those tasks to the bin without asking for confirmation, with the current time as the removal time of every task of one command, prints one line `removed #<id>  <title>  (restore with: tq restore <id>)` per task, and exits with status 0. A repeated ID counts once.

#### Scenario: Remove by ID
- **GIVEN** the user has added `tq add call dentist`
- **WHEN** the user runs `tq rm 1`
- **THEN** the command prints the line `removed #1  call dentist  (restore with: tq restore 1)`
- **AND** the command exits with status 0
- **AND** `tq list` prints `No tasks.`

#### Scenario: Remove with the hash form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq rm "#1"`
- **THEN** the command prints the line `removed #1  buy milk  (restore with: tq restore 1)`

#### Scenario: Several tasks removed at once
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **WHEN** the user runs `tq rm 1 3`
- **THEN** the command prints the lines `removed #1  first  (restore with: tq restore 1)` and `removed #3  third  (restore with: tq restore 3)`
- **AND** `tq list` prints the line `#2  -  -  second`

#### Scenario: Removing a done task
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq rm 1`
- **THEN** the command prints the line `removed #1  buy milk  (restore with: tq restore 1)`

#### Scenario: A repeated ID is removed once
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq rm 1 1`
- **THEN** standard output holds exactly the line `removed #1  buy milk  (restore with: tq restore 1)`
- **AND** the command exits with status 0

### Requirement: Removed tasks stay recorded
The system SHALL keep each removed task, until it is purged, with its ID, title, priority and due time and the time it was removed; `list --bin` shows the removal time in place of the due time. Its ID stays used, as task-capture's "Task identifiers are never reused" says.

#### Scenario: A removed task keeps its ID
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq add second`
- **THEN** the command prints a line starting `added #2  second`

### Requirement: Restore tasks from the bin
The system SHALL provide a `restore` command that takes one or more task IDs, written `3` or `#3`, takes each of those tasks out of the bin, prints one line `restored #<id>  <title>` per task, and exits with status 0; a restored task is as active or as done as it was before it was removed. A repeated ID counts once.

#### Scenario: Restore a task
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1`
- **THEN** the command prints the line `restored #1  buy milk`
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: Restoring does not undo done
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1`
- **THEN** `tq list` prints `No tasks.`
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

#### Scenario: Restore keeps the task's own details
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add call dentist -p high --due tomorrow 9am`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1`
- **THEN** `tq list` prints the line `#1  high  Wed 25 Nov 09:00  call dentist`

#### Scenario: Restore with the hash form
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore "#1"`
- **THEN** the command prints the line `restored #1  buy milk`

#### Scenario: A repeated ID is restored once
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1 1`
- **THEN** standard output holds exactly the line `restored #1  buy milk`
- **AND** the command exits with status 0

### Requirement: Removing or restoring twice is harmless
The system SHALL treat `rm` for a task already in the bin, and `restore` for a task not in the bin, as a success that changes nothing: it says so and exits with status 0. In a command that names several tasks, each task that can be changed is changed and each of the others gets that line, one line per task in the order given.

#### Scenario: Remove twice
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk`
- **AND** the local time is now 09:00
- **AND** the user has run `tq rm 1`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq rm 1`
- **THEN** the command prints the line `#1 is already in the bin` and exits with status 0
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 09:00  buy milk`

#### Scenario: Restore a task that is not in the bin
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq restore 1`
- **THEN** the command prints the line `#1 is not in the bin` and exits with status 0
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: Remove of a removed and an active task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1`
- **AND** the local time is now 09:00
- **WHEN** the user runs `tq rm 1 2`
- **THEN** the command prints the line `#1 is already in the bin` and then the line `removed #2  second  (restore with: tq restore 2)`
- **AND** the command exits with status 0
- **AND** `tq list --bin` prints the lines `#2  -  Tue 24 Nov 09:00  second` and `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: Restore of a removed and an active task
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1 2`
- **THEN** the command prints the line `restored #1  first` and then the line `#2 is not in the bin`
- **AND** the command exits with status 0
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

### Requirement: Refuse unknown task IDs for rm and restore
The system SHALL refuse an `rm` or `restore` command that names a task that does not exist, with an error naming the missing ID and exit status 1, and SHALL NOT change any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros. Text that is not a task ID, and no ID at all, are usage errors, with exit status 2.

#### Scenario: Unknown ID refused by rm
- **WHEN** the user runs `tq rm 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1

#### Scenario: One unknown ID changes nothing for rm
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq rm 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

#### Scenario: Unknown ID refused by restore
- **WHEN** the user runs `tq restore 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1

#### Scenario: No ID given to rm
- **WHEN** the user runs `tq rm`
- **THEN** the command prints the usage error `tq rm: error: the following arguments are required: ID` and exits with status 2

#### Scenario: One unknown ID changes nothing for restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: No ID given to restore
- **WHEN** the user runs `tq restore`
- **THEN** the command prints the usage error `tq restore: error: the following arguments are required: ID` and exits with status 2

#### Scenario: A very long ID is an unknown ID for rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: A very long ID is an unknown ID for restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: An ID of thousands of digits is an unknown ID for rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: Text that is not an ID refused by rm
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq rm milk`
- **THEN** the command prints a usage error and exits with status 2
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: Text that is not an ID refused by restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore milk`
- **THEN** the command prints a usage error and exits with status 2
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

#### Scenario: An ID with leading zeros is named without them by rm
- **WHEN** the user runs `tq rm 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1

#### Scenario: An ID with leading zeros is named without them by restore
- **WHEN** the user runs `tq restore 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1

#### Scenario: An ID of thousands of digits is an unknown ID for restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: ID 0 is an unknown ID for rm
- **WHEN** the user runs `tq rm 0`
- **THEN** the command prints `tq: There is no task #0.` and exits with status 1

#### Scenario: ID 0 is an unknown ID for restore
- **WHEN** the user runs `tq restore 0`
- **THEN** the command prints `tq: There is no task #0.` and exits with status 1

### Requirement: At most 1000 task IDs per rm or restore command
The system SHALL accept up to 1000 task IDs in one `rm` or `restore` command, and SHALL refuse a command with more, before reading or changing any task, with an error saying that at most 1000 task IDs can be given at once and exit status 1. A repeated ID counts towards the limit each time it is given.

#### Scenario: More than 1000 IDs refused by rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm` with the 1001 IDs 1 to 1001
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: More than 1000 IDs refused by restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore` with the 1001 IDs 1 to 1001
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: Exactly 1000 IDs accepted by rm
- **GIVEN** 1000 active tasks with IDs 1 to 1000
- **WHEN** the user runs `tq rm` with the 1000 IDs 1 to 1000
- **THEN** the command exits with status 0
- **AND** `tq list` prints `No tasks.`

#### Scenario: Exactly 1000 IDs accepted by restore
- **GIVEN** 1000 tasks in the bin with IDs 1 to 1000
- **WHEN** the user runs `tq restore` with the 1000 IDs 1 to 1000
- **THEN** the command exits with status 0
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Repeated IDs count towards the limit for rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm` with the ID 1 given 1001 times
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: Repeated IDs count towards the limit for restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore` with the ID 1 given 1001 times
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

### Requirement: One error names every unknown ID for rm and restore
When an `rm` or `restore` command names tasks that do not exist, the system SHALL refuse it, printing nothing on standard output, with an error that names each missing ID once, in the order first given, in one line: `tq: There is no task #8. There is no task #7.` for `tq rm 8 7 8`, as for `done` (task-completion).

#### Scenario: Several unknown IDs refused by rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm 8 7 8`
- **THEN** standard error is the line `tq: There is no task #8. There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: Several unknown IDs refused by restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 8 7 8`
- **THEN** standard error is the line `tq: There is no task #8. There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: Unknown ID refused by rm beside a task already in the bin
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq rm 1 7`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** standard output is empty
- **AND** the command exits with status 1
