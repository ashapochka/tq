# Spec Delta

## MODIFIED Requirements

### Requirement: Refuse unknown task IDs and change nothing
The system SHALL refuse a `done` command that names a task that does not exist, with an error naming the missing ID and a non-zero exit status, and SHALL NOT mark any task when any named task is missing. An ID of any length that names no task is refused this way.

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
- **THEN** the command prints a usage error and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: No ID given
- **WHEN** the user runs `tq done`
- **THEN** the command prints a usage error and exits with a non-zero status

#### Scenario: A very long ID is an unknown ID for done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  first`

## ADDED Requirements

### Requirement: At most 1000 task IDs per done command
The system SHALL accept up to 1000 task IDs in one `done` command, and SHALL refuse a `done` command with more, before reading or changing any task, with an error saying that at most 1000 task IDs can be given at once and a non-zero exit status.

#### Scenario: More than 1000 IDs refused by done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done` with the 1001 IDs 1 to 1001
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: Exactly 1000 IDs accepted by done
- **GIVEN** 1000 active tasks with IDs 1 to 1000
- **WHEN** the user runs `tq done` with the 1000 IDs 1 to 1000
- **THEN** the command exits with status 0
- **AND** `tq list --done` lists 1000 tasks
