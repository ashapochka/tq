## MODIFIED Requirements

### Requirement: A due time must be in the future
The system SHALL refuse a due expression whose time is not in the future, `today` followed by a time of day that has passed and an offset of zero included, but not today's date without a time of day, which "Default time for date-only input" covers, with the error `tq: The due time <YYYY-MM-DD HH:MM> is in the past or now. It must be in the future.`, the time written in local time, and exit status 1, and SHALL NOT change the task database in that case.

#### Scenario: Explicit past date
- **WHEN** the user runs `tq add write report --due "2020-01-01 09:00"`
- **THEN** no task is created
- **AND** the command prints the error `tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.` and exits with status 1

#### Scenario: Today with a time already passed
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add review --due today 8am`
- **THEN** no task is created
- **AND** the command prints an error that ends with `is in the past or now. It must be in the future.` and exits with status 1

#### Scenario: Past date without a time of day
- **WHEN** the user runs `tq add write report --due 2020-01-01`
- **THEN** no task is created
- **AND** the command prints the error `tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.` and exits with status 1

### Requirement: 12-hour and named times of day
The system SHALL accept a time of day written with `am` or `pm`, joined to the time or after a space (such as `9am`, `5:30pm`, `5 pm` or `5:30 pm`), and the words `noon` and `midnight`, resolved to the next future occurrence like any other time of day, and SHALL reject a bare hour with no `am`, `pm` or minutes.

#### Scenario: Afternoon time with minutes
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add call --due 5:30pm`
- **THEN** the task is created with a due time of today at 17:30

#### Scenario: Twelve am means midnight
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add backup --due 12am`
- **THEN** the task is created with a due time of tomorrow at 00:00

#### Scenario: Twelve pm means noon
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add lunch --due 12pm`
- **THEN** the task is created with a due time of today at 12:00

#### Scenario: Noon as a word
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add lunch --due noon`
- **THEN** the task is created with a due time of today at 12:00

#### Scenario: Bare hour rejected
- **WHEN** the user runs `tq add call --due 9`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms and exits with status 1

#### Scenario: Hour and pm as separate words
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add call --due 5 pm`
- **THEN** a task titled "call" is created with a due time of today at 17:00

#### Scenario: Weekday with minutes and pm as separate words
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due fri 5:30 pm`
- **THEN** the task is created with a due time of Friday at 17:30

### Requirement: Reject ambiguous numeric dates
The system SHALL reject a numeric date whose day and month order cannot be known (such as `3/4`, `03.04.2026` or `11-25`), with exit status 1, and SHALL NOT change the task database. The error SHALL suggest an unambiguous form.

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

### Requirement: A date or time outside the calendar or the clock lists the accepted forms
The system SHALL refuse a due expression whose numbers are outside the calendar or the clock (a month past 12, a day past the end of its month, an hour past 23, or past 12 with `am` or `pm`, an hour 0 with `am` or `pm`, a minute past 59), with the error `'<value>' is not a real date and time.` followed by the accepted forms, exit status 1, and nothing stored. A time skipped by a daylight-saving change is read as "A time skipped by a daylight-saving change moves forward" says.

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

## REMOVED Requirements

### Requirement: An unrecognized due expression is refused
**Reason**: Its scenario "Impossible calendar value" restated "A date or time outside the calendar or the clock lists the accepted forms" and checked only the accepted forms; it moves under that requirement and checks the `is not a real date and time.` line (F-03 of the spec review of 2026-12-02). The rest of the requirement returns as "A due expression in no accepted form is refused", with exit status 1.
**Migration**: None: the behavior is unchanged.

## ADDED Requirements

### Requirement: A due expression in no accepted form is refused
The system SHALL reject a due expression that matches none of the accepted forms, with an error that lists the accepted forms and exit status 1, and SHALL NOT change the task database.

#### Scenario: Free-text due time
- **WHEN** the user runs `tq add write report --due blah blah`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms and exits with status 1
