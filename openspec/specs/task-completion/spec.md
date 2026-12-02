# task-completion Specification

## Purpose

Lets a user mark tasks finished so they stop cluttering the list, while keeping a record of what was completed and when, and without risk to the tasks already stored; a task marked done by mistake can be put back on the list with `undo`.

## Requirements

### Requirement: Mark tasks done
The system SHALL provide a `done` command that takes one or more task IDs, written `3` or `#3`, marks each of those tasks as done at the current time, the same time for every task of one command, prints one line `done #<id>  <title>` per task, and exits with status 0. A repeated ID counts once.

#### Scenario: Done by ID
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq done 1`
- **THEN** the command prints the line `done #1  buy milk`
- **AND** the command exits with status 0
- **AND** `tq list` prints `No tasks.`

#### Scenario: Done with the hash form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq done "#1"`
- **THEN** the command prints the line `done #1  buy milk`

#### Scenario: Several tasks done at once
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **WHEN** the user runs `tq done 1 3`
- **THEN** the command prints the lines `done #1  first` and `done #3  third`
- **AND** `tq list` prints the line `#2  -  -  second`

#### Scenario: A repeated ID is done once
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq done 1 1`
- **THEN** standard output holds exactly the line `done #1  buy milk`
- **AND** the command exits with status 0

### Requirement: Refuse unknown task IDs and change nothing
The system SHALL refuse a `done` command that names a task that does not exist, with an error naming the missing ID and exit status 1, and SHALL NOT mark any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros. Text that is not a task ID, and no ID at all, are usage errors, with exit status 2.

#### Scenario: Unknown ID refused
- **WHEN** the user runs `tq done 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1

#### Scenario: One unknown ID changes nothing
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq done 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

#### Scenario: Text that is not an ID refused
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq done milk`
- **THEN** the command prints the usage error `tq done: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.` and exits with status 2
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: No ID given
- **WHEN** the user runs `tq done`
- **THEN** the command prints the usage error `tq done: error: the following arguments are required: ID` and exits with status 2

#### Scenario: A very long ID is an unknown ID for done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: An ID of thousands of digits is an unknown ID for done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: An ID with leading zeros is named without them
- **WHEN** the user runs `tq done 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1

#### Scenario: ID 0 is an unknown ID for done
- **WHEN** the user runs `tq done 0`
- **THEN** the command prints `tq: There is no task #0.` and exits with status 1

### Requirement: Marking done twice is harmless
The system SHALL treat a `done` command for a task that is already done as a success that changes nothing: it keeps the original completion time, says the task is already done, and exits with status 0. In a command that names several tasks, each task that is not done yet is marked and each task already done gets that line, one line per task in the order given.

#### Scenario: Done twice
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk`
- **AND** the local time is now 09:00
- **AND** the user has run `tq done 1`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq done 1`
- **THEN** the command prints the line `#1 is already done` and exits with status 0
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 09:00  buy milk`

#### Scenario: Done of a done and an active task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq done 1`
- **AND** the local time is now 09:00
- **WHEN** the user runs `tq done 1 2`
- **THEN** the command prints the line `#1 is already done` and then the line `done #2  second`
- **AND** the command exits with status 0
- **AND** `tq list --done` prints the lines `#2  -  Tue 24 Nov 09:00  second` and `#1  -  Tue 24 Nov 08:00  first`

### Requirement: A task in the bin cannot be marked done
The system SHALL refuse a `done` command for a task that is in the bin, with an error that says to restore it first and exit status 1, and SHALL NOT mark any task when any named task is in the bin. Unknown IDs are refused first, as "One error names every unknown ID, before tasks in the bin" says.

#### Scenario: Task in the bin refused
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq done 1`
- **THEN** the command prints an error saying task #1 is in the bin and to restore it first, and exits with status 1
- **AND** `tq list --done` prints `No done tasks.`

#### Scenario: One task in the bin changes nothing
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq done 1 2`
- **THEN** the command prints an error saying task #2 is in the bin and to restore it first, and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

### Requirement: Tasks from before completion and removal existed stay active
The system SHALL open a task database created before completion and removal existed without losing any task, SHALL treat each of its tasks as active, and SHALL keep accepting new commands.

#### Scenario: Database from before completion
- **GIVEN** a task database created before completion and removal existed that contains two tasks
- **WHEN** the user runs `tq list`
- **THEN** the command prints a line for each of the two earlier tasks
- **AND** `tq done 1` marks the first task done

#### Scenario: Completion upgrade interrupted
- **GIVEN** a task database created before completion and removal existed that contains two tasks
- **WHEN** `tq list` is interrupted while it opens that database for the first time
- **AND** the user then runs `tq list`
- **THEN** the command prints a line for each of the two earlier tasks

### Requirement: At most 1000 task IDs per done command
The system SHALL accept up to 1000 task IDs in one `done` command, and SHALL refuse a `done` command with more, before reading or changing any task, with an error saying that at most 1000 task IDs can be given at once and exit status 1. A repeated ID counts towards the limit each time it is given.

#### Scenario: More than 1000 IDs refused by done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done` with the 1001 IDs 1 to 1001
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: Exactly 1000 IDs accepted by done
- **GIVEN** 1000 active tasks with IDs 1 to 1000
- **WHEN** the user runs `tq done` with the 1000 IDs 1 to 1000
- **THEN** the command exits with status 0
- **AND** `tq list --done` lists 1000 tasks

#### Scenario: Repeated IDs count towards the limit for done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done` with the ID 1 given 1001 times
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

### Requirement: Undo done
The system SHALL provide an `undo` command that takes one or more task IDs, written `3` or `#3`, puts each of those done tasks back on the active list with its own priority and due time, as if it had never been marked done, prints one line `undone #<id>  <title>` per task, and exits with status 0. A repeated ID counts once.

#### Scenario: Undo a done task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk -p high --due tomorrow 9am`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo 1`
- **THEN** the command prints the line `undone #1  buy milk`
- **AND** the command exits with status 0
- **AND** `tq list` prints the line `#1  high  Wed 25 Nov 09:00  buy milk`
- **AND** `tq list --done` prints `No done tasks.`

#### Scenario: Undo with the hash form
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo "#1"`
- **THEN** the command prints the line `undone #1  buy milk`

#### Scenario: Several tasks undone at once
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq done 1 2 3`
- **WHEN** the user runs `tq undo 1 3`
- **THEN** the command prints the lines `undone #1  first` and `undone #3  third`
- **AND** `tq list --done` prints the line `#2  -  Tue 24 Nov 08:00  second`

#### Scenario: A repeated ID is undone once
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo 1 1`
- **THEN** standard output holds exactly the line `undone #1  buy milk`
- **AND** the command exits with status 0

#### Scenario: Done again after undo records the new time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk`
- **AND** the local time is now 09:00
- **AND** the user has run `tq done 1`
- **AND** the user has run `tq undo 1`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq done 1`
- **THEN** the command prints the line `done #1  buy milk`
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 10:00  buy milk`

### Requirement: Undoing a task that is not done is harmless
The system SHALL treat an `undo` command for a task that is not done as a success that changes nothing: it says the task is not done and exits with status 0. In a command that names several tasks, each done task is undone and each task that is not done gets that line, one line per task in the order given.

#### Scenario: Undo a task that is not done
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq undo 1`
- **THEN** the command prints the line `#1 is not done` and exits with status 0
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: Undo of a done and a not-done task
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo 1 2`
- **THEN** the command prints the line `undone #1  first` and then the line `#2 is not done`
- **AND** the command exits with status 0
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

### Requirement: A task in the bin cannot be undone
The system SHALL refuse an `undo` command for a task that is in the bin, with an error that says to restore it first and exit status 1, and SHALL NOT change any task when any named task is in the bin. Unknown IDs are refused first, as "One error names every unknown ID, before tasks in the bin" says.

#### Scenario: Undo of a task in the bin refused
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq undo 1`
- **THEN** the command prints `tq: Task #1 is in the bin; restore it first with: tq restore 1` and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00 (done)  buy milk`

#### Scenario: One task in the bin changes nothing for undo
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq done 1 2`
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq undo 1 2`
- **THEN** the command prints an error saying task #2 is in the bin and to restore it first, and exits with status 1
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

### Requirement: Refuse unknown task IDs for undo and change nothing
The system SHALL refuse an `undo` command that names a task that does not exist, with an error naming the missing ID and exit status 1, and SHALL NOT change any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros. Text that is not a task ID, and no ID at all, are usage errors, with exit status 2.

#### Scenario: Unknown ID refused by undo
- **WHEN** the user runs `tq undo 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1

#### Scenario: One unknown ID changes nothing for undo
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: A very long ID is an unknown ID for undo
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with status 1
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: An ID with leading zeros is named without them by undo
- **WHEN** the user runs `tq undo 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1

#### Scenario: ID 0 is an unknown ID for undo
- **WHEN** the user runs `tq undo 0`
- **THEN** the command prints `tq: There is no task #0.` and exits with status 1

#### Scenario: An ID of thousands of digits is an unknown ID for undo
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: Text that is not an ID refused by undo
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo milk`
- **THEN** the command prints the usage error `tq undo: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.` and exits with status 2
- **AND** `tq list` prints `No tasks.`

#### Scenario: No ID given to undo
- **WHEN** the user runs `tq undo`
- **THEN** the command prints the usage error `tq undo: error: the following arguments are required: ID` and exits with status 2

### Requirement: At most 1000 task IDs per undo command
The system SHALL accept up to 1000 task IDs in one `undo` command, and SHALL refuse an `undo` command with more, before reading or changing any task, with an error saying that at most 1000 task IDs can be given at once and exit status 1. A repeated ID counts towards the limit each time it is given.

#### Scenario: More than 1000 IDs refused by undo
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo` with the 1001 IDs 1 to 1001
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: Exactly 1000 IDs accepted by undo
- **GIVEN** 1000 done tasks with IDs 1 to 1000
- **WHEN** the user runs `tq undo` with the 1000 IDs 1 to 1000
- **THEN** the command exits with status 0
- **AND** `tq list` lists 1000 tasks

#### Scenario: Repeated IDs count towards the limit for undo
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo` with the ID 1 given 1001 times
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list` prints `No tasks.`

### Requirement: One hint names every task in the bin
When `done` or `undo` refuses tasks that are in the bin, the system SHALL print one line that names every such task, in the order given, with one `restore` command for all of them: `tq: Task #1 is in the bin; restore it first with: tq restore 1` for one task, `tq: Tasks #1 and #2 are in the bin; restore them first with: tq restore 1 2` for two, and `tq: Tasks #1, #2 and #3 are in the bin; restore them first with: tq restore 1 2 3` for three or more.

#### Scenario: Several tasks in the bin refused by done
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq done 1 2`
- **THEN** the command prints `tq: Tasks #1 and #2 are in the bin; restore them first with: tq restore 1 2` and exits with status 1

#### Scenario: Several tasks in the bin refused by undo
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq done 1 2 3`
- **AND** the user has run `tq rm 3 1 2`
- **WHEN** the user runs `tq undo 3 1 2`
- **THEN** the command prints `tq: Tasks #3, #1 and #2 are in the bin; restore them first with: tq restore 3 1 2` and exits with status 1

### Requirement: One error names every unknown ID, before tasks in the bin
When a `done` or `undo` command names tasks that do not exist, the system SHALL refuse it, printing nothing on standard output, with an error that names each missing ID once, in the order first given, in one line: `tq: There is no task #8. There is no task #7.` for `tq done 8 7 8`. Unknown IDs SHALL be checked before tasks in the bin: a command that names both is refused for the unknown IDs alone.

#### Scenario: Several unknown IDs refused by done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done 8 7 8`
- **THEN** standard error is the line `tq: There is no task #8. There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: Unknown ID refused by done before a task in the bin
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq done 2 7`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1

#### Scenario: Unknown ID refused by done beside a task already done
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq done 1 7`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** standard output is empty
- **AND** the command exits with status 1

#### Scenario: Several unknown IDs refused by undo
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo 8 7 8`
- **THEN** standard error is the line `tq: There is no task #8. There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: Unknown ID refused by undo before a task in the bin
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq undo 2 7`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1
