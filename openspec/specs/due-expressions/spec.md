# due-expressions Specification

## Purpose

Says how `tq` reads a due expression, the words after `--due` and after `tq when`: its forms, its refusals, the daylight-saving changes, an unknown `TZ`, which is warned about in one line and read as UTC, and how a due time is written.

## Requirements

### Requirement: An absolute date and time
The system SHALL accept `--due "YYYY-MM-DD HH:MM"` as a local date and time and SHALL store it as the task's due time.

#### Scenario: Future absolute due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** no task has been added yet
- **WHEN** the user runs `tq add write report --due "2026-11-25 09:00"`
- **THEN** the task is created with a due time of 2026-11-25 09:00 local time
- **AND** the command prints the line `added #1  write report  (due Wed 25 Nov 09:00)`

### Requirement: A relative offset
The system SHALL accept `--due +<n>m`, `+<n>h` and `+<n>d`, where `<n>` is a whole number, as an offset from the current time in minutes, hours and days. An offset of zero is not in the future and is refused as "A due time must be in the future" says.

#### Scenario: Offset in hours
- **WHEN** the user runs `tq add call dentist --due +2h`
- **THEN** the task is created with a due time two hours after the current time

#### Scenario: Zero offset
- **WHEN** the user runs `tq add call dentist --due +0m`
- **THEN** no task is created
- **AND** the command prints an error that ends with `is in the past or now. It must be in the future.` and exits with status 1

### Requirement: A time of day alone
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

#### Scenario: Time of day equal to now
- **GIVEN** the local time is 09:00
- **WHEN** the user runs `tq add stand-up --due 09:00`
- **THEN** the task is created with a due time of tomorrow at 09:00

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
The system SHALL ignore letter case, extra whitespace and the filler word `at` in a due expression, and SHALL accept `@` between the date and the time.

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

### Requirement: A time skipped by a daylight-saving change moves forward
The system SHALL read a local time that does not exist, because the clocks move forward over it that night, as the time the same distance after the change, and SHALL show that time in the confirmation.

#### Scenario: Due time in the daylight-saving gap
- **GIVEN** the local time zone is Europe/Berlin
- **AND** the local date is Tuesday 24 November 2026
- **AND** no task has been added yet
- **WHEN** the user runs `tq add call --due 2027-03-28 02:30`
- **THEN** the task is created with a due time of 28 March 2027 at 03:30 local time
- **AND** the command prints the line `added #1  call  (due Sun 28 Mar 2027 03:30)`

### Requirement: Due times end before 31 December 9999
The system SHALL refuse a due expression whose local due time is on or after 31 December 9999, an offset of any size included, with an error that quotes the value, says it is too far in the future and names the limit, and SHALL NOT change the task database.

#### Scenario: Last day of year 9999 refused
- **WHEN** the user runs `tq add far --due 9999-12-31 23:59`
- **THEN** no task is created
- **AND** the command prints `tq: '9999-12-31 23:59' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

#### Scenario: First minute of 31 December 9999 refused
- **WHEN** the user runs `tq add far --due 9999-12-31 00:00`
- **THEN** no task is created
- **AND** the command prints `tq: '9999-12-31 00:00' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

#### Scenario: Huge offset refused
- **WHEN** the user runs `tq add far --due +99999999d`
- **THEN** no task is created
- **AND** the command prints `tq: '+99999999d' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

#### Scenario: Day before the limit accepted
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add far --due 9999-12-30 23:59`
- **THEN** the command prints the line `added #1  far  (due Thu 30 Dec 9999 23:59)`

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

### Requirement: How a due time is written
The system SHALL write a due time, wherever it shows one except in an error message that names it, in the user's local time zone as the weekday, the day, the month, the year only when it is not the current year, and the time on the 24-hour clock (`Wed 25 Nov 09:00`, `Fri 5 Mar 2027 14:00`), and SHALL keep it in a form that does not change meaning if the local time zone or daylight-saving offset changes.

#### Scenario: Confirmation uses local time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** no task has been added yet
- **WHEN** the user runs `tq add review --due "2026-11-25 09:00"`
- **THEN** the command prints the line `added #1  review  (due Wed 25 Nov 09:00)`

### Requirement: A time repeated by a daylight-saving change means its first instant
The system SHALL read a local time that happens twice, because the clocks move back over it that night, as its first instant, the one before the change.

#### Scenario: Due time in the daylight-saving overlap
- **GIVEN** the local time zone is Europe/Berlin
- **AND** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add call --due 2027-10-31 02:30`
- **WHEN** the local time zone changes to UTC+00:00
- **AND** the user runs `tq list`
- **THEN** the due column of the task reads `Sun 31 Oct 2027 00:30`

### Requirement: An unknown time zone is reported
When the `TZ` environment variable names neither a time zone the system knows nor a rule with an offset (such as `EST5EDT` or `UTC-3`), the system SHALL print the warning line `tq: warning: TZ is '<value>', which is not a known time zone; times are read and shown in UTC.` on standard error before anything else, and SHALL go on with the command, reading and showing times in UTC, with the exit status the command has without the warning.

#### Scenario: Unknown time zone warned about
- **GIVEN** `TZ` is set to `Nowhere/Land`
- **AND** the current time is 2026-11-24 08:00 UTC
- **WHEN** the user runs `tq when 2026-11-25 09:00`
- **THEN** standard error is the line `tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.`
- **AND** the command prints `Wed 25 Nov 09:00` and exits with status 0

#### Scenario: Unknown time zone warned about before an error
- **GIVEN** `TZ` is set to `Nowhere/Land`
- **WHEN** the user runs `tq when blah`
- **THEN** the first line of standard error is the line `tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.`
- **AND** the second line of standard error starts with `tq: Unrecognized due time 'blah'.`
- **AND** standard output is empty
- **AND** the command exits with status 1

#### Scenario: Time zone written as an offset rule is not warned about
- **GIVEN** `TZ` is set to `UTC-3`, the rule for three hours ahead of UTC
- **AND** the current time is 2026-11-24 08:00 UTC
- **WHEN** the user runs `tq when +1h`
- **THEN** the command prints `Tue 24 Nov 12:00` and exits with status 0
- **AND** nothing is written to standard error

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
