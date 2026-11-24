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
The system SHALL reject an expression in `when` for exactly the same reasons and with the same messages as `add --due` does, with a non-zero exit status.

#### Scenario: Preview of an invalid expression
- **WHEN** the user runs `tq when 3/4 10:00`
- **THEN** the command prints the same ambiguity error that `tq add review --due 3/4 10:00` prints
- **AND** exits with a non-zero status
- **AND** no task is created
