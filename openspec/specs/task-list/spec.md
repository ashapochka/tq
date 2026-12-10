# task-list Specification

## Purpose

Lets a user read back their active tasks, most urgent first, with due times in their own time zone and overdue tasks marked, and review the tasks they have completed or removed, without any risk of changing the data.

## Requirements

### Requirement: List the stored tasks
The system SHALL provide a `list` command that prints one line per active task, meaning one that is neither done nor in the bin, and exits with status 0. Each line has four columns separated by two spaces: the task's ID written `#<id>`, its priority (`high`, `low`, or `-` for medium), its due time or `-` when it has none, and its title in full.

#### Scenario: Task with every field
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add call dentist -p high --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  high  Wed 25 Nov 09:00  call dentist`
- **AND** the command exits with status 0

#### Scenario: Task with medium priority and no due time
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  -  buy milk`

#### Scenario: Title with punctuation printed in full
- **GIVEN** the user has added the task titled "call mom & dad (urgent!)"
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  -  call mom & dad (urgent!)`

### Requirement: Say so when there are no tasks
The system SHALL print `No tasks.` and exit with status 0 when there is no active task.

#### Scenario: No tasks stored
- **WHEN** the user runs `tq list` and no task has been added
- **THEN** the command prints `No tasks.`
- **AND** the command exits with status 0

### Requirement: Most urgent tasks first
The system SHALL order the tasks printed by `list` without a view option by priority (high, then medium, then low), then by due time with the soonest first and tasks without a due time last, then by ID with the lowest first.

#### Scenario: Higher priority first
- **GIVEN** the user has added `tq add errand -p low`, then `tq add report -p high`, then `tq add chores`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "report", "chores", "errand"

#### Scenario: Soonest due time first within a priority
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add later --due fri 5pm`, then `tq add sooner --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "sooner", "later"

#### Scenario: Task without a due time after dated tasks of the same priority
- **GIVEN** the user has added `tq add whenever`, then `tq add dated --due fri 5pm`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "dated", "whenever"

#### Scenario: Same priority and due time ordered by ID
- **GIVEN** the user has added `tq add first --due fri 5pm`, then `tq add second --due fri 5pm`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "first", "second"

#### Scenario: Priority outranks due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add urgent-later -p high --due fri 5pm`, then `tq add soon-medium --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "urgent-later", "soon-medium"

### Requirement: Show due times in local time
The system SHALL write each due time as due-expressions says ("How a due time is written"), in the local time zone at the moment `list` runs.

#### Scenario: Due time in the local time zone
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** the user has added `tq add review --due "2026-11-25 09:00"`
- **WHEN** the user runs `tq list`
- **THEN** the due column of the task reads `Wed 25 Nov 09:00`

#### Scenario: Year shown when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add visa --due "2027-03-05 14:00"`
- **WHEN** the user runs `tq list`
- **THEN** the due column of the task reads `Fri 5 Mar 2027 14:00`

#### Scenario: Due time keeps its meaning when the time zone changes
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** the user has added `tq add review --due "2026-11-25 09:00"`
- **WHEN** the local time zone changes to UTC+01:00
- **AND** the user runs `tq list`
- **THEN** the due column of the task reads `Wed 25 Nov 07:00`

### Requirement: Mark overdue tasks
The system SHALL follow the due time of a task with ` (overdue)` when that time is now or earlier, and SHALL NOT mark a task whose due time is in the future or that has no due time.

#### Scenario: Past due time marked overdue
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add stand-up --due 09:00` at 08:00
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 09:00 (overdue)  stand-up`

#### Scenario: Due time exactly now marked overdue
- **GIVEN** the user has added `tq add call --due +1h` at 08:00
- **AND** the local time is now 09:00
- **WHEN** the user runs `tq list`
- **THEN** the due column of the task ends with `(overdue)`

#### Scenario: Future due time not marked
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add review --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  Wed 25 Nov 09:00  review`
- **AND** the output does not contain `overdue`

#### Scenario: Task without a due time never overdue
- **GIVEN** the user has added `tq add buy milk`
- **AND** the local time is now a week later
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  -  buy milk`
- **AND** the output does not contain `overdue`

### Requirement: Align the columns
The system SHALL pad the ID, priority and due columns to the width of their widest entry so that every title starts in the same place, without adding spaces after the title.

#### Scenario: Titles line up
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add a -p high --due fri 5pm`, then `tq add b`, then `tq add c -p low --due "2027-03-05 14:00"`
- **WHEN** the user runs `tq list`
- **THEN** every title starts in the same column
- **AND** no line ends with a space

### Requirement: Listing changes nothing
The system SHALL leave every stored task exactly as it was when `list` runs, so that running it again prints the same result.

#### Scenario: Listing twice
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list` twice
- **THEN** both runs print the same output
- **AND** each run prints the line `#1  -  -  buy milk`
- **AND** the stored task is unchanged

### Requirement: List accepts only a view option
The system SHALL accept after `list` only the option `--done` or the option `--bin`, written in full and one at a time, besides `--help` as program-help says, and SHALL reject any other argument, an abbreviation of either option, or both options together, with a usage error and exit status 2, and SHALL NOT print the task list in that case.

#### Scenario: Extra argument rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list soon`
- **THEN** the command prints a usage error and exits with status 2
- **AND** the command does not print the task list

#### Scenario: Both views at once rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --done --bin`
- **THEN** the command prints a usage error and exits with status 2
- **AND** the command does not print the task list

#### Scenario: Abbreviated view option rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --don`
- **THEN** the command prints a usage error naming `--don` and exits with status 2
- **AND** the command does not print the task list

### Requirement: Done and removed tasks are not listed
The system SHALL leave a done task and a removed task out of the default list, and SHALL print `No tasks.` when every task is done or removed.

#### Scenario: Done task hidden from the list
- **GIVEN** the user has added `tq add buy milk`, then `tq add call dentist`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#2  -  -  call dentist`
- **AND** the output does not contain `buy milk`

#### Scenario: Removed task hidden from the list
- **GIVEN** the user has added `tq add buy milk`, then `tq add call dentist`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#2  -  -  call dentist`
- **AND** the output does not contain `buy milk`

#### Scenario: Every task done or removed
- **GIVEN** the user has added `tq add buy milk`, then `tq add call dentist`
- **AND** the user has run `tq done 1`
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq list`
- **THEN** the command prints `No tasks.`

### Requirement: Show the done tasks
The system SHALL print, for `list --done`, one line per done task that is not in the bin, in the same four columns as `list` but with the completion time, written like a due time, in place of the due time, most recently completed first and then highest ID first, and SHALL print `No done tasks.` when there are none.

#### Scenario: Done view shows the completion time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add call dentist -p high`
- **AND** the local time is now 10:00
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq list --done`
- **THEN** the command prints the line `#1  high  Tue 24 Nov 10:00  call dentist`

#### Scenario: Done view lists the latest first
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the local time is now 09:00
- **AND** the user has run `tq done 1`
- **AND** the local time is now 10:00
- **AND** the user has run `tq done 2`
- **WHEN** the user runs `tq list --done`
- **THEN** the tasks are listed in the order "second", "first"

#### Scenario: Done view lists the highest ID first among tasks done at once
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq done 1 3 2`
- **WHEN** the user runs `tq list --done`
- **THEN** the tasks are listed in the order "third", "second", "first"

#### Scenario: Done view titles line up
- **GIVEN** the user has added `tq add a -p high`, then `tq add b`, then `tq add c -p low`
- **AND** the user has run `tq done 1 2 3`
- **WHEN** the user runs `tq list --done`
- **THEN** every title starts in the same column
- **AND** no line ends with a space

#### Scenario: Done view is never marked overdue
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add stand-up --due 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq list --done`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 10:00  stand-up`
- **AND** the output does not contain `overdue`

#### Scenario: Nothing done yet
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --done`
- **THEN** the command prints `No done tasks.`
- **AND** the command exits with status 0

#### Scenario: Removed done task not in the done view
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq list --done`
- **THEN** the command prints `No done tasks.`

### Requirement: Show the bin
The system SHALL print, for `list --bin`, one line per removed task, in the same four columns as `list` but with the removal time, written like a due time, in place of the due time and followed by ` (done)` for a task that was also done, most recently removed first and then highest ID first, and SHALL print `Nothing in the bin.` when it is empty.

#### Scenario: Bin view shows the removal time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk`
- **AND** the local time is now 10:00
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq list --bin`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 10:00  buy milk`

#### Scenario: Bin view marks a done task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **AND** the local time is now 10:00
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq list --bin`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 10:00 (done)  buy milk`

#### Scenario: Bin view lists the latest removal first
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the local time is now 09:00
- **AND** the user has run `tq rm 1`
- **AND** the local time is now 10:00
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq list --bin`
- **THEN** the tasks are listed in the order "second", "first"

#### Scenario: Bin view lists the highest ID first among tasks removed at once
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq rm 1 3 2`
- **WHEN** the user runs `tq list --bin`
- **THEN** the tasks are listed in the order "third", "second", "first"

#### Scenario: Empty bin
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --bin`
- **THEN** the command prints `Nothing in the bin.`
- **AND** the command exits with status 0

### Requirement: Reading the tasks does not wait for a writer
While another program holds a write lock on a task database that an earlier run of this version of `tq` has already opened (so it needs no upgrade), `tq list`, in every view, SHALL NOT wait for that lock: it SHALL show the tasks as they were before that program's unfinished change, and SHALL exit with status 0. A command that changes tasks, and the first use of a database that has to be created or upgraded, wait as task-storage's "A changing command waits up to five seconds for a writer" says.

#### Scenario: Listing while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** another program holds a write lock on the task database, has written a task "second" that it has not yet saved, and keeps the lock for longer than five seconds
- **WHEN** the user runs `tq list` while the lock is still held
- **THEN** the command prints the line `#1  -  -  first` and no line with "second"
- **AND** exits with status 0 before the lock is released

#### Scenario: Listing the done view while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq list --done` while the lock is still held
- **THEN** the command prints one task line, for task 1 "first"
- **AND** exits with status 0 before the lock is released

#### Scenario: Listing the bin view while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq list --bin` while the lock is still held
- **THEN** the command prints one task line, for task 1 "first"
- **AND** exits with status 0 before the lock is released
