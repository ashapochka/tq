## MODIFIED Requirements

### Requirement: A due expression in no accepted form is refused with the forms listed
The system SHALL reject a due expression that matches none of the accepted forms, with an error that lists the accepted forms, among them the year-first date with dots and that only the month, day and hour may drop a leading zero, and exit status 1, and SHALL NOT change the task database. A year-first date with a trailing dot, with spaces after its dots, with mixed separators or with a month or day of three or more digits is in no accepted form: a space after its dot is no whitespace to ignore.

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

#### Scenario: Year-first date with a three-digit part is in no accepted form
- **WHEN** the user runs `tq add review --due 2027-001-31`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: Unrecognized due time '2027-001-31'.` and lists the accepted forms
- **AND** exits with status 1

#### Scenario: Year-first date with only a year and a month is in no accepted form
- **WHEN** the user runs `tq add review --due 2027-1`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: Unrecognized due time '2027-1'.` and lists the accepted forms
- **AND** exits with status 1

#### Scenario: Time with a one-digit minute is in no accepted form
- **WHEN** the user runs `tq add call --due "2027-03-05 9:5"`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: Unrecognized due time '2027-03-05 9:5'.` and lists the accepted forms
- **AND** exits with status 1

#### Scenario: The accepted forms say leading zeros are optional
- **WHEN** the user runs `tq add review --due blah`
- **THEN** the command prints an error that contains `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00)`
- **AND** exits with status 1
