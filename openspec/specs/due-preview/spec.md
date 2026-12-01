# due-preview Specification

## Purpose

Lets a user check how a due-time expression will be read before using it, so that forgiving input can be trusted without creating or cleaning up test tasks.

## Requirements

### Requirement: Preview a due expression
The system SHALL provide a `when` command that takes the same words as the `--due` value, prints the weekday, date and time they resolve to in local time, adding the year only when it is not the current year, and SHALL NOT create or change any task.

#### Scenario: Preview of a valid expression
- **GIVEN** the local date is Tuesday 24 November 2026 and the time is 08:00
- **WHEN** the user runs `tq when fri 5pm`
- **THEN** the command prints `Fri 27 Nov 17:00` and exits with status 0
- **AND** no task is created

#### Scenario: Preview shows the year when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026 and the time is 08:00
- **WHEN** the user runs `tq when 2027-03-05 14:00`
- **THEN** the command prints `Fri 5 Mar 2027 14:00` and exits with status 0

### Requirement: Preview reports the same errors as add
The system SHALL reject an expression in `when` for exactly the same reasons as `add --due` does, with a non-zero exit status and the same message, except for the hints about the command line: `when` SHALL NOT advise about a title, and its example of a time SHALL be written as a `when` command.

#### Scenario: Preview of an invalid expression
- **WHEN** the user runs `tq when 3/4 10:00`
- **THEN** the command prints the same ambiguity error that `tq add review --due 3/4 10:00` prints
- **AND** exits with a non-zero status
- **AND** no task is created

#### Scenario: Preview of a due time followed by other words
- **WHEN** the user runs `tq when tomorrow 9am call`
- **THEN** the command prints an error listing the accepted due formats that ends with `Only 'tomorrow 9am' reads as a due time.`
- **AND** exits with status 1

#### Scenario: Preview of today after the default time
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq when today`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq when today 17:00.`
- **AND** exits with status 1

#### Scenario: Preview of a due value starting with a dash
- **WHEN** the user runs `tq when -1h`
- **THEN** the command prints an error listing the accepted due formats
- **AND** exits with status 1

### Requirement: Preview takes only the words of a due time
The system SHALL refuse `tq when` with no words with a usage error that starts with `usage: tq when` and exit status 2. A word given to `when` that starts with a dash, other than a dash and a digit and other than `--help` and `-h`, SHALL be a usage error that names it and ends with the line `tq when: give only the words of a due time, for example: tq when tomorrow 9am.`, with exit status 2.

#### Scenario: Preview with no expression
- **WHEN** the user runs `tq when`
- **THEN** standard error starts with `usage: tq when`
- **AND** the command exits with status 2

#### Scenario: Option given to preview
- **WHEN** the user runs `tq when -p high`
- **THEN** the command prints a usage error naming `-p` whose last line is `tq when: give only the words of a due time, for example: tq when tomorrow 9am.`
- **AND** the command exits with status 2
