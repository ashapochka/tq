## MODIFIED Requirements

### Requirement: Default time for date-only input
The system SHALL use 09:00 local time when a due expression gives a date but no time of day. When that date is today and 09:00 has already passed or is now, the system SHALL reject `today` and a date written with its year, with the example of a time that task-capture's "The example of a time is a whole add command" gives for `add` (and due-preview for `when`), and SHALL read a weekday name as the same weekday next week and a month and day without a year as the same date next year.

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

#### Scenario: Midnight as a word
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add backup --due midnight`
- **THEN** the task is created with a due time of tomorrow at 00:00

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
