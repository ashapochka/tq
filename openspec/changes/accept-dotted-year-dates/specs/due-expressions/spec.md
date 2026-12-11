## MODIFIED Requirements

### Requirement: Additional numeric date and separator forms
The system SHALL accept the date written as `YYYY/MM/DD` or `YYYY.MM.DD`, with the same separator between its parts, the date and time joined by `T` as in `YYYY-MM-DDTHH:MM`, and an hour written with one digit.

#### Scenario: Slash separated year-first date
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due "2027/03/05 14:00"`
- **THEN** the task is created with a due time of 5 March 2027 at 14:00

#### Scenario: T separator between date and time
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due 2027-03-05T14:00`
- **THEN** the task is created with a due time of 5 March 2027 at 14:00

#### Scenario: One-digit hour
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due "2027-03-05 9:30"`
- **THEN** the task is created with a due time of 5 March 2027 at 09:30

#### Scenario: Dot separated year-first date
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due "2027.03.05 14:00"`
- **THEN** the task is created with a due time of 5 March 2027 at 14:00

#### Scenario: Dot separated year-first date joined to its time by T
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due 2027.03.05T14:00`
- **THEN** the task is created with a due time of 5 March 2027 at 14:00

#### Scenario: Dot separated year-first date without a time
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add review --due 2027.01.31`
- **THEN** the task is created with a due time of 31 January 2027 at 09:00

## REMOVED Requirements

### Requirement: A due expression in no accepted form is refused
**Reason**: its sentence and scenario name `2027.01.31` as in no accepted form, which this change reverses; OpenSpec refuses a MODIFIED requirement that drops a scenario.
**Migration**: replaced by the ADDED requirement "A due expression in no accepted form is refused with the forms listed", which keeps "Free-text due time".

## ADDED Requirements

### Requirement: A due expression in no accepted form is refused with the forms listed
The system SHALL reject a due expression that matches none of the accepted forms, with an error that lists the accepted forms, the year-first date with dots among them, and exit status 1, and SHALL NOT change the task database. A year-first date with a trailing dot, with spaces after its dots or with mixed separators is in no accepted form: a space after its dot is no whitespace to ignore.

#### Scenario: Free-text due time
- **WHEN** the user runs `tq add write report --due blah blah`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms and exits with status 1

#### Scenario: Year-first date with a trailing dot is in no accepted form
- **WHEN** the user runs `tq add review --due 2027.01.31.`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: Unrecognized due time '2027.01.31.'.` and names the form `YYYY.MM.DD HH:MM`
- **AND** exits with status 1

#### Scenario: Year-first date with spaces after its dots is in no accepted form
- **WHEN** the user runs `tq add review --due 2027. 01. 31`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: Unrecognized due time '2027. 01. 31'.`
- **AND** exits with status 1

#### Scenario: Year-first date with mixed separators is in no accepted form
- **WHEN** the user runs `tq add review --due "2027.03-05 14:00"`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: Unrecognized due time '2027.03-05 14:00'.` and lists the accepted forms
- **AND** exits with status 1
