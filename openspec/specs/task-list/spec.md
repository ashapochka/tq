# task-list Specification

## Purpose

Lets a user read back the tasks they have stored, most urgent first, with due times in their own time zone and overdue tasks marked, without any risk of changing the data.

## Requirements

### Requirement: List the stored tasks
The system SHALL provide a `list` command that prints one line per stored task and exits with status 0. Each line has four columns separated by two spaces: the task's ID written `#<id>`, its priority (`high`, `low`, or `-` for medium), its due time or `-` when it has none, and its title in full.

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
The system SHALL print `No tasks.` and exit with status 0 when no task is stored.

#### Scenario: No tasks stored
- **WHEN** the user runs `tq list` and no task has been added
- **THEN** the command prints `No tasks.`
- **AND** the command exits with status 0

### Requirement: Most urgent tasks first
The system SHALL order the listed tasks by priority (high, then medium, then low), then by due time with the soonest first and tasks without a due time last, then by ID with the lowest first.

#### Scenario: Higher priority first
- **GIVEN** the user has added `tq add errand -p low`, then `tq add report -p high`, then `tq add chores`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "report", "chores", "errand"

#### Scenario: Soonest due time first within a priority
- **GIVEN** the user has added `tq add later --due fri 5pm`, then `tq add sooner --due tomorrow 9am`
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
- **GIVEN** the user has added `tq add urgent-later -p high --due fri 5pm`, then `tq add soon-medium --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "urgent-later", "soon-medium"

### Requirement: Show due times in local time
The system SHALL write each due time in the local time zone as weekday, day, month and time, adding the year only when it is not the current year, as the confirmation after `add` does.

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
- **GIVEN** the user has added `tq add a -p high --due fri 5pm`, then `tq add b`, then `tq add c -p low --due "2027-03-05 14:00"`
- **WHEN** the user runs `tq list`
- **THEN** every title starts in the same column
- **AND** no line ends with a space

### Requirement: Listing changes nothing
The system SHALL leave every stored task exactly as it was when `list` runs, so that running it again prints the same result.

#### Scenario: Listing twice
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list` twice
- **THEN** both runs print the same output
- **AND** the stored task is unchanged

### Requirement: List takes no arguments
The system SHALL reject any argument after `list` with a usage error and a non-zero exit status, and SHALL NOT print the task list in that case.

#### Scenario: Extra argument rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list soon`
- **THEN** the command prints a usage error and exits with a non-zero status
- **AND** the command does not print the task list
