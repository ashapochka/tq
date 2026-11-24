# Spec Delta

## MODIFIED Requirements

### Requirement: Reject unrecognized due formats
The system SHALL reject a `--due` value that matches none of the accepted forms, with an error that lists the accepted forms, and SHALL NOT write anything to storage.

#### Scenario: Unintelligible due text
- **WHEN** the user runs `tq add write report --due blah blah`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted due formats and exits with a non-zero status

#### Scenario: Impossible calendar value
- **WHEN** the user runs `tq add write report --due "2026-13-45 25:99"`
- **THEN** no task is created
- **AND** the command exits with a non-zero status

## ADDED Requirements

### Requirement: Named days as dates
The system SHALL accept `today`, `tomorrow` and weekday names (full or three-letter, such as `friday` or `fri`) as the date part of a due time, optionally followed by a time of day.

#### Scenario: Tomorrow with a time
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add stand-up --due tomorrow 9am`
- **THEN** the task is created with a due time of Wednesday at 09:00

#### Scenario: Weekday later this week
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due fri 17:30`
- **THEN** the task is created with a due time of Friday at 17:30 of the same week

#### Scenario: Full weekday name
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due Friday 5pm`
- **THEN** the task is created with a due time of Friday at 17:00 of the same week

### Requirement: Weekday resolves to the next future occurrence
The system SHALL resolve a weekday name to the earliest date, today included, on which the resulting due time is in the future.

#### Scenario: Same weekday still ahead today
- **GIVEN** the local time is 08:00 on a Monday
- **WHEN** the user runs `tq add review --due mon 5pm`
- **THEN** the task is created with a due time of today at 17:00

#### Scenario: Same weekday already passed today
- **GIVEN** the local time is 18:00 on a Monday
- **WHEN** the user runs `tq add review --due mon 5pm`
- **THEN** the task is created with a due time of next Monday at 17:00
- **AND** the command does not report an error

### Requirement: Default time for date-only input
The system SHALL use 09:00 local time when a due value gives a date but no time of day, and SHALL reject a date-only value for today when 09:00 has already passed.

#### Scenario: Date only gets the default time
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due fri`
- **THEN** the task is created with a due time of Friday at 09:00

#### Scenario: Today with the default time already passed
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add review --due today`
- **THEN** no task is created
- **AND** the command prints an error saying 09:00 has passed and a time is needed, and exits with a non-zero status

### Requirement: Month-name dates
The system SHALL accept a month name (full or three-letter) with a day number in either order, and an optional four-digit year, as the date part of a due time. Without a year it SHALL use the earliest year for which the due time is in the future.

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

### Requirement: Additional numeric date and separator forms
The system SHALL accept the date written as `YYYY/MM/DD`, the date and time joined by `T` as in `YYYY-MM-DDTHH:MM`, and an hour written with one digit.

#### Scenario: Slash separated year-first date
- **WHEN** the user runs `tq add visa --due "2027/03/05 14:00"`
- **THEN** the task is created with a due time of 5 March 2027 at 14:00

#### Scenario: T separator between date and time
- **WHEN** the user runs `tq add visa --due 2027-03-05T14:00`
- **THEN** the task is created with a due time of 5 March 2027 at 14:00

#### Scenario: One-digit hour
- **WHEN** the user runs `tq add visa --due "2027-03-05 9:30"`
- **THEN** the task is created with a due time of 5 March 2027 at 09:30

### Requirement: 12-hour and named times of day
The system SHALL accept a time of day written with `am` or `pm` (such as `9am` or `5:30pm`) and the words `noon` and `midnight`, resolved to the next future occurrence like any other time of day, and SHALL reject a bare hour with no `am`, `pm` or minutes.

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
- **AND** the command prints an error listing the accepted due formats and exits with a non-zero status

### Requirement: Combined and spelled-out offsets
The system SHALL accept offsets that combine units (`+1h30m`), weeks (`+1w`), and the spelled-out form `in <n> <unit>` with minutes, hours, days or weeks, in singular or plural.

#### Scenario: Hours and minutes combined
- **WHEN** the user runs `tq add call --due +1h30m`
- **THEN** the task is created with a due time ninety minutes after the current time

#### Scenario: Weeks
- **WHEN** the user runs `tq add review --due +1w`
- **THEN** the task is created with a due time seven days after the current time

#### Scenario: Spelled-out offset
- **WHEN** the user runs `tq add call --due in 2 hours`
- **THEN** the task is created with a due time two hours after the current time

### Requirement: Forgiving input shape
The system SHALL ignore letter case, extra whitespace and the filler word `at` in a due value, and SHALL accept `@` between the date and the time.

#### Scenario: Mixed case and extra spaces
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due "  TOMORROW    9AM "`
- **THEN** the task is created with a due time of Wednesday at 09:00

#### Scenario: Filler word at
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due tomorrow at 9am`
- **THEN** the task is created with a due time of Wednesday at 09:00

#### Scenario: Compact joiner
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due fri@5pm`
- **THEN** the task is created with a due time of Friday at 17:00

### Requirement: Reject ambiguous numeric dates
The system SHALL reject a numeric date whose day and month order cannot be known (such as `3/4`, `03.04.2026` or `11-25`), and SHALL NOT write anything to storage. The error SHALL suggest an unambiguous form.

#### Scenario: Slash date with unknown order
- **WHEN** the user runs `tq add review --due 3/4 10:00`
- **THEN** no task is created
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with a non-zero status

#### Scenario: Dotted date with unknown order
- **WHEN** the user runs `tq add review --due 03.04.2026`
- **THEN** no task is created
- **AND** the command exits with a non-zero status

#### Scenario: Month-first dashed date
- **WHEN** the user runs `tq add review --due 11-25`
- **THEN** no task is created
- **AND** the command exits with a non-zero status

### Requirement: Due value spanning several words
The system SHALL read all words after `--due`, up to the next option or a `--` separator, as one due value, so that a due value needs no quotes. A due value that swallows the title words SHALL be rejected with an error that mentions the `--` separator.

#### Scenario: Due words after the title
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add call dentist --due tomorrow 9am`
- **THEN** a task titled "call dentist" is created with a due time of Wednesday at 09:00

#### Scenario: Due words before the title with a separator
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add --due tomorrow 9am -- call dentist`
- **THEN** a task titled "call dentist" is created with a due time of Wednesday at 09:00

#### Scenario: Due words before the title without a separator
- **WHEN** the user runs `tq add --due tomorrow 9am call dentist`
- **THEN** no task is created
- **AND** the command prints an error mentioning the `--` separator and exits with a non-zero status

### Requirement: Confirmation names the interpreted due date
The system SHALL show the weekday and calendar date of the interpreted due time, together with the time of day, in the confirmation line.

#### Scenario: Weekday and date shown
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add review --due fri 5pm`
- **THEN** the confirmation line shows the due time as `Fri 27 Nov 17:00`
