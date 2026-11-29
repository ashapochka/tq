# task-completion Specification

## Purpose

Lets a user mark tasks finished so they stop cluttering the list, while keeping a record of what was completed and when, and without risk to the tasks already stored; a task marked done by mistake can be put back on the list with `undo`.

## Requirements

### Requirement: Mark tasks done
The system SHALL provide a `done` command that takes one or more task IDs, written `3` or `#3`, marks each of those tasks as done at the current time, prints one line `done #<id>  <title>` per task, and exits with status 0.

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

### Requirement: Refuse unknown task IDs and change nothing
The system SHALL refuse a `done` command that names a task that does not exist, with an error naming the missing ID and a non-zero exit status, and SHALL NOT mark any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros.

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

#### Scenario: An ID of thousands of digits is an unknown ID for done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: An ID with leading zeros is named without them
- **WHEN** the user runs `tq done 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1

### Requirement: Marking done twice is harmless
The system SHALL treat a `done` command for a task that is already done as a success that changes nothing: it keeps the original completion time, says the task is already done, and exits with status 0.

#### Scenario: Done twice
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk`
- **AND** the local time is now 09:00
- **AND** the user has run `tq done 1`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq done 1`
- **THEN** the command prints the line `#1 is already done` and exits with status 0
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 09:00  buy milk`

### Requirement: A task in the bin cannot be marked done
The system SHALL refuse a `done` command for a task that is in the bin, with an error that says to restore it first and a non-zero exit status, and SHALL NOT mark any task when any named task is in the bin.

#### Scenario: Task in the bin refused
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq done 1`
- **THEN** the command prints an error saying task #1 is in the bin and to restore it first, and exits with a non-zero status
- **AND** `tq list --done` prints `No done tasks.`

#### Scenario: One task in the bin changes nothing
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq done 1 2`
- **THEN** the command prints an error saying task #2 is in the bin and to restore it first, and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  first`

### Requirement: Tasks from before completion and removal existed stay active
The system SHALL open a task database created before completion and removal existed without losing any task, SHALL treat each of its tasks as active, and SHALL keep accepting new commands.

#### Scenario: Database from before completion
- **GIVEN** a task database created before completion and removal existed that contains two tasks
- **WHEN** the user runs `tq list`
- **THEN** the command prints a line for each of the two earlier tasks
- **AND** `tq done 1` marks the first task done

#### Scenario: Completion upgrade interrupted
- **GIVEN** a task database created before completion and removal existed that contains two tasks
- **WHEN** `tq list` is interrupted while it opens that database for the first time
- **AND** the user then runs `tq list`
- **THEN** the command prints a line for each of the two earlier tasks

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
