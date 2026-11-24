# task-capture Specification

## Purpose

Lets a user capture a task from the command line, optionally scheduled for a due time, with minimal typing and with stored data that survives crashes and interrupts.

## Requirements

### Requirement: Add a task from the command line
The system SHALL provide an `add` command that creates a task whose title is the words given after the command, joined by single spaces, without requiring the title to be quoted.

#### Scenario: Title given as separate words
- **WHEN** the user runs `tq add write report`
- **THEN** a task titled "write report" is created
- **AND** the command prints the new task's ID and title and exits with status 0

#### Scenario: Title given as a single quoted argument
- **WHEN** the user runs `tq add "don't forget milk"`
- **THEN** a task titled "don't forget milk" is created

#### Scenario: Task without a due time
- **WHEN** the user runs `tq add buy milk` with no `--due` option
- **THEN** the task is created with no due time
- **AND** the confirmation shows no due time

### Requirement: Prompt for a missing title
The system SHALL prompt for the title when `add` is run with no title words, and SHALL read the entered line as the title without any shell interpretation.

#### Scenario: Title entered at the prompt
- **WHEN** the user runs `tq add` with no title words and enters `call mom & dad` at the "Title:" prompt
- **THEN** a task titled "call mom & dad" is created

#### Scenario: Prompt answered with an empty line
- **WHEN** the user runs `tq add` and submits an empty or whitespace-only line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

### Requirement: Reject an empty title
The system SHALL reject a task whose title is empty after trimming whitespace, and SHALL NOT write anything to storage in that case.

#### Scenario: Only options given
- **WHEN** the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
- **THEN** no task is created
- **AND** the command exits with a non-zero status

### Requirement: Schedule a task with an absolute date and time
The system SHALL accept `--due "YYYY-MM-DD HH:MM"` as a local date and time and SHALL store it as the task's due time.

#### Scenario: Future absolute due time
- **WHEN** the user runs `tq add write report --due "2026-11-25 09:00"` and that local time is in the future
- **THEN** the task is created with a due time of 2026-11-25 09:00 local time
- **AND** the confirmation shows that due time in local time

### Requirement: Schedule a task with a relative offset
The system SHALL accept `--due +<n>m`, `+<n>h` and `+<n>d`, where `<n>` is a whole number, as an offset from the current time in minutes, hours and days. An offset of zero is read like any other time that is not in the future and is refused.

#### Scenario: Offset in hours
- **WHEN** the user runs `tq add call dentist --due +2h`
- **THEN** the task is created with a due time two hours after the current time

#### Scenario: Zero offset
- **WHEN** the user runs `tq add call dentist --due +0m`
- **THEN** no task is created
- **AND** the command prints an error saying the due time must be in the future and exits with a non-zero status

### Requirement: Schedule a task with a time of day
The system SHALL accept `--due HH:MM` (24-hour, local time) and SHALL resolve it to the next occurrence of that time: today if it is still in the future, otherwise tomorrow.

#### Scenario: Time of day later today
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add stand-up --due 09:00`
- **THEN** the task is created with a due time of today at 09:00

#### Scenario: Time of day already passed today
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add stand-up --due 09:00`
- **THEN** the task is created with a due time of tomorrow at 09:00
- **AND** the command does not report an error

### Requirement: Reject a due time in the past
The system SHALL reject an explicit date and time that is not in the future, and SHALL NOT write anything to storage in that case.

#### Scenario: Explicit past date
- **WHEN** the user runs `tq add write report --due "2020-01-01 09:00"`
- **THEN** no task is created
- **AND** the command prints an error saying the due time is in the past and exits with a non-zero status

### Requirement: Reject unrecognized due formats
The system SHALL reject a `--due` value that matches none of the accepted forms, with an error that lists the accepted forms, and SHALL NOT write anything to storage.

#### Scenario: Free-text due time
- **WHEN** the user runs `tq add write report --due blah blah`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted due formats and exits with a non-zero status

#### Scenario: Impossible calendar value
- **WHEN** the user runs `tq add write report --due "2026-13-45 25:99"`
- **THEN** no task is created
- **AND** the command exits with a non-zero status

### Requirement: Task identifiers are never reused
The system SHALL assign each task an integer ID that is greater than every ID previously assigned, including IDs of tasks that no longer exist.

#### Scenario: Sequential IDs
- **WHEN** the user adds two tasks one after the other
- **THEN** the first is assigned an ID and the second is assigned a strictly larger ID

### Requirement: Display times in local time
The system SHALL show due times to the user in the user's local time zone, and SHALL store them in a form that does not change meaning if the local time zone or daylight-saving offset changes.

#### Scenario: Confirmation uses local time
- **WHEN** a task is added with a due time
- **THEN** the confirmation shows the due time in the local time zone

#### Scenario: Due time keeps its meaning when the time zone changes
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** the user has added `tq add review --due "2026-11-25 09:00"`
- **WHEN** the local time zone changes to UTC+01:00
- **AND** the user runs `tq list`
- **THEN** the due column of the task reads `Wed 25 Nov 07:00`

### Requirement: Durable and atomic storage
The system SHALL persist each task so that an interrupted or crashing command leaves either the complete task or no trace of it, never a partial record, and SHALL refuse to use a data location under `/mnt`, where WSL mounts Windows drives and file locking is unreliable.

#### Scenario: Command interrupted during add
- **WHEN** `tq add` is interrupted at any point before it prints its confirmation
- **THEN** storage contains either the complete new task or no new task
- **AND** later `tq add` commands still work

#### Scenario: Two terminals add at the same time
- **WHEN** two `tq add` commands run at the same moment in different terminals
- **THEN** both tasks are stored with different IDs
- **AND** neither command fails because of the other

#### Scenario: First run
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs `tq add first task`
- **THEN** the data location is created and the task is stored

#### Scenario: Data location on a Windows mount refused
- **GIVEN** the data location is under `/mnt/c`
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints an error telling the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem and exits with a non-zero status
- **AND** no task is created
- **AND** nothing is created at that location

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

### Requirement: Confirmation names the interpreted due time
The system SHALL show the weekday and calendar date of the interpreted due time, together with the time of day, in the confirmation line, adding the year only when it is not the current year.

#### Scenario: Weekday and date shown
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add review --due fri 5pm`
- **THEN** the confirmation line shows the due time as `Fri 27 Nov 17:00`

#### Scenario: Confirmation shows the year when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due "2027-03-05 14:00"`
- **THEN** the confirmation line shows the due time as `Fri 5 Mar 2027 14:00`
