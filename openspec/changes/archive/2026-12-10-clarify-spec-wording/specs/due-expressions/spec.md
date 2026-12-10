## MODIFIED Requirements

### Requirement: Month-name dates
The system SHALL accept a month name (full or three-letter) with a day number in either order, and an optional four-digit year, as the date part of a due time. Without a year it SHALL use the earliest year in which that day exists and the due time is in the future, so that `feb 29` is the next leap day. A day that does not exist in the year given, or in any year, SHALL be refused as "A date or time outside the calendar or the clock lists the accepted forms" says.

#### Scenario: Month name before the day
- **GIVEN** the local date is 24 November 2026
- **WHEN** the user runs `tq add taxes --due dec 15 10:00`
- **THEN** the task is created with a due time of 15 December 2026 at 10:00

#### Scenario: Day before the month name
- **GIVEN** the local date is 24 November 2026
- **WHEN** the user runs `tq add taxes --due 15 Dec 10:00`
- **THEN** the task is created with a due time of 15 December 2026 at 10:00

#### Scenario: Month and day already passed this year
- **GIVEN** the local date is 24 November 2026
- **WHEN** the user runs `tq add gym --due jan 5`
- **THEN** the task is created with a due time of 5 January 2027 at 09:00

#### Scenario: Month name with an explicit year
- **GIVEN** the local date is 24 November 2026
- **WHEN** the user runs `tq add visa --due mar 3 2028 14:00`
- **THEN** the task is created with a due time of 3 March 2028 at 14:00

#### Scenario: Leap day without a year
- **GIVEN** the local date is 24 November 2026
- **WHEN** the user runs `tq add leap --due feb 29`
- **THEN** the task is created with a due time of 29 February 2028 at 09:00

#### Scenario: Month-name date in a year without that day refused
- **WHEN** the user runs `tq add leap --due feb 29 2027`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: 'feb 29 2027' is not a real date and time.` and lists the accepted forms
- **AND** exits with status 1

#### Scenario: Month-name date that never exists refused
- **WHEN** the user runs `tq add leap --due feb 30`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: 'feb 30' is not a real date and time.` and lists the accepted forms
- **AND** exits with status 1

### Requirement: Reject ambiguous numeric dates
The system SHALL reject a numeric date that does not start with a four-digit year (such as `3/4`, `25/11`, `03.04.2026` or `11-25`), since it does not guess the order of its day and month, with exit status 1, and SHALL NOT change the task database. The error SHALL suggest an unambiguous form.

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
- **WHEN** the user runs `tq add review --due 25/11 10:00`
- **THEN** no task is created
- **AND** the command prints an error that starts `tq: '25/11' could be day-month or month-day.` and exits with status 1

### Requirement: Default time for date-only input
The system SHALL use 09:00 local time when a due expression gives a date but no time of day. When that date is today and 09:00 has already passed or is now, the system SHALL reject `today` and a date written with its year, with the example of a time that task-capture's "The example of a time is a whole add command" gives for `add` (and due-preview for `when`), and SHALL read a weekday name as the same weekday next week and a month and day without a year as "Month-name dates" says.

#### Scenario: Date only gets the default time
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due fri`
- **THEN** the task is created with a due time of Friday at 09:00

#### Scenario: Today with the default time already passed
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add review --due today`
- **THEN** no task is created
- **AND** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due today 17:00.`
- **AND** exits with status 1

#### Scenario: Today at exactly the default time
- **GIVEN** the local time is 09:00
- **WHEN** the user runs `tq add review --due today`
- **THEN** no task is created
- **AND** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due today 17:00.`
- **AND** exits with status 1

#### Scenario: Today's weekday without a time after the default time
- **GIVEN** the local date is Monday 23 November 2026
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq add review --due mon`
- **THEN** the task is created with a due time of Monday 30 November 2026 at 09:00

#### Scenario: Today's month and day without a time after the default time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq add review --due nov 24`
- **THEN** the task is created with a due time of 24 November 2027 at 09:00

#### Scenario: Today's full date without a time after the default time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq add review --due 2026-11-24`
- **THEN** no task is created
- **AND** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due 2026-11-24 17:00.`
- **AND** exits with status 1

#### Scenario: Leap day given on a leap day after its default time
- **GIVEN** the local date is Tuesday 29 February 2028
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq add leap --due feb 29`
- **THEN** the task is created with a due time of 29 February 2032 at 09:00
