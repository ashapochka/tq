## MODIFIED Requirements

### Requirement: Refuse unknown task IDs and change nothing
The system SHALL refuse a `done` command that names a task that does not exist, with an error naming the missing ID and a non-zero exit status, and SHALL NOT mark any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros. Text that is not a task ID, and no ID at all, are usage errors, with exit status 2.

#### Scenario: Unknown ID refused
- **WHEN** the user runs `tq done 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status

#### Scenario: One unknown ID changes nothing
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq done 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status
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
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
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

### Requirement: Refuse unknown task IDs for undo and change nothing
The system SHALL refuse an `undo` command that names a task that does not exist, with an error naming the missing ID and a non-zero exit status, and SHALL NOT change any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros. Text that is not a task ID, and no ID at all, are usage errors, with exit status 2.

#### Scenario: Unknown ID refused by undo
- **WHEN** the user runs `tq undo 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status

#### Scenario: One unknown ID changes nothing for undo
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: A very long ID is an unknown ID for undo
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq undo 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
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
