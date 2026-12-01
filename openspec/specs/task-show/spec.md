# task-show Specification

## Purpose

Lets a user look at tasks by their IDs with `tq <ID>...`, whatever their state.

## Requirements

### Requirement: Show tasks by ID
The system SHALL read a command whose first word is a task ID, `3` or `"#3"`, as the task ID form: task IDs, then optionally `--due` (task-rescheduling). Without `--due`, it SHALL print the named tasks on standard output, one line per task in the order first given, a repeated ID once, change nothing, and exit with status 0. Its only options SHALL be `--due` and `--help`; any other word after the IDs is a usage error, exit status 2.

#### Scenario: Show a task by its ID
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call dentist -p high --due today 09:00`
- **WHEN** the user runs each of `tq 1` and `tq "#1"`
- **THEN** each prints the line `#1  high  Tue 24 Nov 09:00  call dentist`
- **AND** each exits with status 0

#### Scenario: Shown in the order given, a repeated ID once
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq 2 1 2`
- **THEN** standard output is the line `#2  -  -  second` followed by the line `#1  -  -  first`
- **AND** the command exits with status 0

#### Scenario: Unknown ID refused by the ID form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq 1 7`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** standard output is empty
- **AND** the command exits with status 1

#### Scenario: A word that is not an ID refused by the ID form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs each of `tq 1 x` and `tq 1 -p high`
- **THEN** each prints a usage error and exits with status 2
- **AND** `tq list` prints exactly the line `#1  -  -  buy milk`

#### Scenario: Help for the task ID form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq 1 --help`
- **THEN** standard output starts with `usage: tq ID [ID ...] [--due WORD [WORD ...]]`
- **AND** standard output holds no line with `buy milk`
- **AND** the command exits with status 0

### Requirement: A shown task's line marks its state
The system SHALL lay out each line of the task ID form as `tq list` lays out the active list (ID, priority, due time, title, the columns aligned), with ` (done)` after the due time of a done task, ` (in the bin)` after that of a task in the bin, and ` (done, in the bin)` after that of a task that is both. ` (overdue)` SHALL be shown only for an active task. A task with no due time shows `-` as its due time, followed by any of these marks.

#### Scenario: Show done tasks and tasks in the bin
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`, then `tq add third --due today 09:00`
- **AND** the user has run `tq done 1`, then `tq rm 2`, then `tq done 3`, then `tq rm 3`
- **WHEN** the user runs each of `tq 1`, `tq 2` and `tq 3`
- **THEN** they print the lines `#1  -  - (done)  first`, `#2  -  - (in the bin)  second` and `#3  -  Tue 24 Nov 09:00 (done, in the bin)  third` respectively

#### Scenario: Show an overdue task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add stand-up --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq 1`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 09:00 (overdue)  stand-up`

#### Scenario: A done task past its due time is not shown overdue
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add stand-up --due today 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq 1`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 09:00 (done)  stand-up`

### Requirement: At most 1000 task IDs per task ID form
The system SHALL accept up to 1000 task IDs in one task ID form command, and SHALL refuse one with more, with or without `--due`, before reading or changing any task, with the error `done` gives for too many IDs and exit status 1. A repeated ID counts towards the limit each time it is given.

#### Scenario: More than 1000 IDs refused by the ID form
- **GIVEN** the user has added `tq add call`
- **WHEN** the user runs `tq` with the 1001 IDs 1 to 1001, and then the same followed by `--due +1h`
- **THEN** each prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  call`

#### Scenario: Exactly 1000 IDs accepted by the ID form
- **GIVEN** 1000 active tasks with IDs 1 to 1000
- **WHEN** the user runs `tq` with the 1000 IDs 1 to 1000
- **THEN** the command prints 1000 lines
- **AND** the command exits with status 0
