## MODIFIED Requirements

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
