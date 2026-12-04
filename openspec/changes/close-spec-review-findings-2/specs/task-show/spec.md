## MODIFIED Requirements

### Requirement: Showing tasks does not wait for a writer
While another program holds a write lock on a task database that an earlier run of this version of `tq` has already opened (so it needs no upgrade), the task ID form without `--due` SHALL NOT wait for that lock: it SHALL answer from the tasks as they were before that program's unfinished change, with the output and exit status that "Show tasks by ID" gives.

#### Scenario: Showing a task while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** another program holds a write lock on the task database, has marked task 1 done but not yet saved it, and keeps the lock for longer than five seconds
- **WHEN** the user runs `tq 1` while the lock is still held
- **THEN** the command prints the line `#1  -  -  first`, with no `(done)`
- **AND** exits with status 0 before the lock is released

## ADDED Requirements

### Requirement: An unknown ID in the task ID form is named without leading zeros
An ID of any length that names no task SHALL be refused by the task ID form, with or without `--due`, with `tq: There is no task #<number>.`, the number written without leading zeros, and exit status 1.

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
