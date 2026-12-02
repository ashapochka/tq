## MODIFIED Requirements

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

## ADDED Requirements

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
