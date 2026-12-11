## RENAMED Requirements

- FROM: `### Requirement: Reject ambiguous numeric dates`
- TO: `### Requirement: Refuse numeric dates that do not start with a four-digit year`

## MODIFIED Requirements

### Requirement: Refuse numeric dates that do not start with a four-digit year
The system SHALL refuse a numeric date that does not start with a four-digit year (such as `25/11` or `26-11-25`), without guessing its order, change nothing, exit with status 1 and print to standard error the single line `tq: '<date>' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example <example> or jan 31.`, not the accepted forms' list; `<date>` is the date as typed, without a time, and `<example>` the next 31 January after today.

#### Scenario: Slash date with unknown order
- **WHEN** the user runs `tq add review --due 3/4 10:00`
- **THEN** no task is created
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with status 1

#### Scenario: Dotted date with unknown order
- **WHEN** the user runs `tq add review --due 03.04.2026`
- **THEN** no task is created
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with status 1

#### Scenario: Month-first dashed date
- **WHEN** the user runs `tq add review --due 11-25`
- **THEN** no task is created
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with status 1

#### Scenario: Day above twelve in a numeric date refused
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add review --due 25/11 10:00`
- **THEN** no task is created
- **AND** standard error is the line `tq: '25/11' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.`
- **AND** the command exits with status 1

#### Scenario: Two-digit year first refused
- **WHEN** the user runs `tq add review --due 26-11-25`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: '26-11-25' is refused: a numeric date must start with a four-digit year.` and exits with status 1

#### Scenario: Refusal example moves to the next year on 31 January
- **GIVEN** the local date is Sunday 31 January 2027
- **WHEN** the user runs `tq add review --due 3/4`
- **THEN** no task is created
- **AND** standard error is the line `tq: '3/4' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2028-01-31 or jan 31.`
- **AND** the command exits with status 1

### Requirement: A due expression in no accepted form is refused
The system SHALL reject a due expression that matches none of the accepted forms, with an error that lists the accepted forms and exit status 1, and SHALL NOT change the task database. A year-first date written with dots, such as `2027.01.31`, is in no accepted form.

#### Scenario: Free-text due time
- **WHEN** the user runs `tq add write report --due blah blah`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms and exits with status 1

#### Scenario: Year-first date with dots is in no accepted form
- **WHEN** the user runs `tq add review --due 2027.01.31`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: Unrecognized due time '2027.01.31'.` and exits with status 1
