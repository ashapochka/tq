## MODIFIED Requirements

### Requirement: Refuse unknown task IDs for rm and restore
The system SHALL refuse an `rm` or `restore` command that names a task that does not exist, with an error naming the missing ID and a non-zero exit status, and SHALL NOT change any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros. Text that is not a task ID, and no ID at all, are usage errors, with exit status 2.

#### Scenario: Unknown ID refused by rm
- **WHEN** the user runs `tq rm 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status

#### Scenario: One unknown ID changes nothing for rm
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq rm 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

#### Scenario: Unknown ID refused by restore
- **WHEN** the user runs `tq restore 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status

#### Scenario: No ID given to rm
- **WHEN** the user runs `tq rm`
- **THEN** the command prints the usage error `tq rm: error: the following arguments are required: ID` and exits with status 2

#### Scenario: One unknown ID changes nothing for restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: No ID given to restore
- **WHEN** the user runs `tq restore`
- **THEN** the command prints the usage error `tq restore: error: the following arguments are required: ID` and exits with status 2

#### Scenario: A very long ID is an unknown ID for rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: A very long ID is an unknown ID for restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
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
