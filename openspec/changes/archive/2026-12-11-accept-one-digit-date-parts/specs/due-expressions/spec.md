## MODIFIED Requirements

### Requirement: Additional numeric date and separator forms
The system SHALL accept the date written as `YYYY/MM/DD` or `YYYY.MM.DD`, with the same separator between its parts, the month and the day of a year-first date written with one or two digits each, the date and time joined by `T` as in `YYYY-MM-DDTHH:MM`, and an hour written with one digit.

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

#### Scenario: Year-first date with a one-digit month and day
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs each of `tq add review --due 2027.1.31`, `tq add review --due 2027-1-31` and `tq add review --due 2027/1/31`
- **THEN** each creates a task with a due time of 31 January 2027 at 09:00

#### Scenario: Year-first date with mixed digit widths
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs each of `tq add visa --due 2027-01-5` and `tq add visa --due 2027-1-05`
- **THEN** each creates a task with a due time of 5 January 2027 at 09:00

#### Scenario: Year-first date with one-digit parts and a time after a space
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs each of `tq add visa --due "2027/1/31 09:00"` and `tq add visa --due "2027.1.31 9:00"`
- **THEN** each creates a task with a due time of 31 January 2027 at 09:00

#### Scenario: One-digit year-first date joined to its time by T
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due 2027-3-5T9:30`
- **THEN** the task is created with a due time of 5 March 2027 at 09:30

### Requirement: A date or time outside the calendar or the clock lists the accepted forms
The system SHALL refuse a due expression whose numbers are outside the calendar or the clock (a month 0 or past 12, a day 0 or past the end of its month, an hour past 23, or past 12 with `am` or `pm`, an hour 0 with `am` or `pm`, a minute past 59), with the error `'<value>' is not a real date and time.` followed by the accepted forms, exit status 1, and nothing stored. A time skipped by a daylight-saving change is read as "A time skipped by a daylight-saving change moves forward" says.

#### Scenario: Hour outside the clock refused with the accepted forms
- **WHEN** the user runs each of `tq add call --due 13 pm` and `tq add call --due 0 am`
- **THEN** each prints an error that starts `tq: '<value>' is not a real date and time.`, with `<value>` being `13 pm` and `0 am` respectively, and lists the accepted forms
- **AND** each exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: Day outside the calendar refused with the accepted forms
- **WHEN** the user runs `tq add call --due 2026-02-30 10:00`
- **THEN** the command prints an error that starts `tq: '2026-02-30 10:00' is not a real date and time.` and lists the accepted forms
- **AND** exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: Impossible calendar value
- **WHEN** the user runs `tq add write report --due "2026-13-45 25:99"`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: '2026-13-45 25:99' is not a real date and time.` and lists the accepted forms
- **AND** exits with status 1

#### Scenario: One-digit date outside the calendar refused with the accepted forms
- **WHEN** the user runs each of `tq add call --due 2027-2-30`, `tq add call --due 2027-13-1`, `tq add call --due 2027-0-5` and `tq add call --due 2027-1-0`
- **THEN** each prints an error that starts `tq: '<value>' is not a real date and time.`, with `<value>` being `2027-2-30`, `2027-13-1`, `2027-0-5` and `2027-1-0` respectively, and lists the accepted forms
- **AND** each exits with status 1
- **AND** `tq list` prints `No tasks.`

### Requirement: A due expression in no accepted form is refused with the forms listed
The system SHALL reject a due expression that matches none of the accepted forms, with an error that lists the accepted forms, the year-first date with dots and the note that leading zeros are optional among them, and exit status 1, and SHALL NOT change the task database. A year-first date with a trailing dot, with spaces after its dots, with mixed separators or with a month or day of three or more digits is in no accepted form: a space after its dot is no whitespace to ignore.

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
- **THEN** the command prints an error that contains `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (for example 2026-11-25 09:00 or 2027.1.31 9:00)`
- **AND** exits with status 1
