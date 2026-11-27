## MODIFIED Requirements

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
