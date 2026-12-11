# task-show Specification

## Purpose

Defines the task ID form `tq <ID>...`: showing tasks by ID whatever their state, its limit of 1000 IDs and its unknown-ID error, with or without `--due` (rescheduling is task-rescheduling), showing tasks without waiting for a writer, and the hint when a command name follows the IDs.

## Requirements

### Requirement: Show tasks by ID
The system SHALL read a command whose first word is a task ID, `3` or `#3`, as the task ID form: task IDs, then optionally `--due` (task-rescheduling). Without `--due`, it SHALL print each named task's line on standard output, in the order first given, repeats once, change nothing and exit 0; with an unknown ID it prints none and refuses as "An unknown ID in the task ID form is named without leading zeros" says. A word after the IDs other than `--due`, `--help` or `-h` is a usage error, exit 2.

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

#### Scenario: Short help for the task ID form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq 1 -h`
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

#### Scenario: A task in the bin past its due time is not shown overdue
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add stand-up --due today 09:00`
- **AND** the user has run `tq rm 1`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq 1`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 09:00 (in the bin)  stand-up`

#### Scenario: Shown tasks' titles line up
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second --due today 09:00`, then `tq add third`
- **AND** the user has run `tq done 1`, then `tq rm 1`
- **WHEN** the user runs `tq 1 2 3`
- **THEN** every title starts in the same column
- **AND** no line ends with a space
- **AND** the command exits with status 0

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

#### Scenario: Repeated IDs count towards the limit for the ID form
- **GIVEN** the user has added `tq add call`
- **WHEN** the user runs `tq` with the ID 1 given 1001 times
- **THEN** the command prints `tq: At most 1000 task IDs can be given at once; 1001 were given.` on standard error
- **AND** the command exits with status 1

### Requirement: A command name after the IDs gets a hint
When the first word after the leading task IDs names a command that takes task IDs (`done`, `undo`, `rm`, `restore` or `purge`, or `dup` when one task ID is given), the system SHALL end the usage error with the line `tq: to run <command> on these tasks, write: tq <command> <the other words in their order>`, and exit with status 2, changing nothing. Any other word gets the usage error alone.

#### Scenario: Command name after the IDs hinted
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq 1 done`
- **THEN** standard error ends with the line `tq: error: argument ID: 'done' is not a task ID. Write the number, like 3 or #3.` followed by the line `tq: to run done on these tasks, write: tq done 1`
- **AND** the command exits with status 2
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: Hint keeps the other words in their order
- **WHEN** the user runs `tq 1 "#2" rm 3`
- **THEN** the last line of standard error is `tq: to run rm on these tasks, write: tq rm 1 '#2' 3`
- **AND** the command exits with status 2

#### Scenario: Duplicate after one ID hinted
- **WHEN** the user runs `tq 4 dup --due fri`
- **THEN** the last line of standard error is `tq: to run dup on these tasks, write: tq dup 4 --due fri`
- **AND** the command exits with status 2

#### Scenario: Word that takes no task IDs gets no hint
- **WHEN** the user runs each of `tq 1 list` and `tq 1 2 dup`
- **THEN** the last line of standard error of each is the usage error naming the word, `tq: error: argument ID: 'list' is not a task ID. Write the number, like 3 or #3.` and `tq: error: argument ID: 'dup' is not a task ID. Write the number, like 3 or #3.`
- **AND** each exits with status 2

### Requirement: A hint's words are written for the shell
The system SHALL write each word of that hint for a POSIX shell, in single quotes when it holds a character the shell reads specially (`#` and `'` included), with control characters escaped as program-help says.

#### Scenario: Hint quotes a word with an apostrophe for the shell
- **WHEN** the user runs `tq 1 rm "don't"`
- **THEN** the last line of standard error is `tq: to run rm on these tasks, write: tq rm 1 'don'"'"'t'`
- **AND** the command exits with status 2

### Requirement: Showing tasks does not wait for a writer
While another program holds a write lock on a task database that an earlier run of this version of `tq` has already opened (so it needs no upgrade), the task ID form without `--due` SHALL NOT wait for that lock: it SHALL answer from the tasks as they were before that program's unfinished change, with the output and exit status that "Show tasks by ID" gives.

#### Scenario: Showing a task while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** another program holds a write lock on the task database, has marked task 1 done but not yet saved it, and keeps the lock for longer than five seconds
- **WHEN** the user runs `tq 1` while the lock is still held
- **THEN** the command prints the line `#1  -  -  first`, with no `(done)`
- **AND** exits with status 0 before the lock is released

### Requirement: An unknown ID in the task ID form is named without leading zeros
An ID of any length that names no task SHALL be refused by the task ID form, with or without `--due`, with `tq: There is no task #<number>.`, the number written without leading zeros, and exit status 1. Several unknown IDs SHALL be named in one line, each once, in the order first given, as `done` names them (task-completion).

#### Scenario: ID 0 is an unknown ID for the ID form
- **WHEN** the user runs `tq 0`
- **THEN** standard error is the line `tq: There is no task #0.`
- **AND** the command exits with status 1

#### Scenario: An ID with leading zeros is named without them by the ID form
- **WHEN** the user runs `tq 007`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1

#### Scenario: A very long unknown ID refused by the ID form
- **WHEN** the user runs `tq 99999999999999999999`
- **THEN** standard error is the line `tq: There is no task #99999999999999999999.`
- **AND** the command exits with status 1

#### Scenario: An ID with leading zeros is named without them by the ID form with --due
- **WHEN** the user runs `tq 007 --due +1h`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1

#### Scenario: Several unknown IDs refused by the ID form
- **WHEN** the user runs `tq 8 7 8`
- **THEN** standard error is the line `tq: There is no task #8. There is no task #7.`
- **AND** the command exits with status 1

#### Scenario: Several unknown IDs refused by the ID form with --due
- **WHEN** the user runs `tq 8 7 8 --due +1h`
- **THEN** standard error is the line `tq: There is no task #8. There is no task #7.`
- **AND** the command exits with status 1

#### Scenario: An ID of thousands of digits is an unknown ID for the ID form
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: An ID of thousands of digits is an unknown ID for the ID form with --due
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq` with the ID made of `1234567890` written 440 times (4400 digits), followed by `--due +1h`
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`
