## MODIFIED Requirements

### Requirement: Add a task from the command line
The system SHALL provide an `add` command that creates a task whose title is the words given after the command, joined by single spaces, without requiring the title to be quoted. It SHALL confirm the new task with one line: `added #<id>  <title>`, followed by `  [<priority>]` when the priority is not medium, followed by `  (due <due time>)` when the task has a due time.

#### Scenario: Title given as separate words
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add write report`
- **THEN** a task titled "write report" is created
- **AND** the command prints the line `added #1  write report` and exits with status 0

#### Scenario: Title given as a single quoted argument
- **WHEN** the user runs `tq add "don't forget milk"`
- **THEN** a task titled "don't forget milk" is created

#### Scenario: Task without a due time
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add buy milk` with no `--due` option
- **THEN** the task is created with no due time
- **AND** the command prints the line `added #1  buy milk`

#### Scenario: Confirmation with a priority and a due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** no task has been added yet
- **WHEN** the user runs `tq add call -p high --due "2026-11-25 09:00"`
- **THEN** the command prints the line `added #1  call  [high]  (due Wed 25 Nov 09:00)`

### Requirement: Reject an empty title
The system SHALL reject a task whose title is empty after trimming whitespace, whether the title comes from the command line or from the prompt, with an error saying a title is required and a non-zero exit status, and SHALL NOT write anything to storage in that case. Title words that hold only whitespace are refused at once, without asking for a title.

#### Scenario: Only options given
- **WHEN** the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

#### Scenario: Whitespace-only title argument
- **WHEN** the user runs `tq add "   "`
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status
- **AND** the command does not print the `Title:` prompt

### Requirement: Reject a due time in the past
The system SHALL reject an explicit date and time that is not in the future, `today` followed by a time of day that has passed included, and SHALL NOT write anything to storage in that case.

#### Scenario: Explicit past date
- **WHEN** the user runs `tq add write report --due "2020-01-01 09:00"`
- **THEN** no task is created
- **AND** the command prints an error saying the due time is in the past and exits with a non-zero status

#### Scenario: Today with a time already passed
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add review --due today 8am`
- **THEN** no task is created
- **AND** the command prints an error saying the due time is in the past and exits with a non-zero status

### Requirement: Display times in local time
The system SHALL show due times to the user in the user's local time zone, and SHALL store them in a form that does not change meaning if the local time zone or daylight-saving offset changes.

#### Scenario: Confirmation uses local time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** no task has been added yet
- **WHEN** the user runs `tq add review --due "2026-11-25 09:00"`
- **THEN** the command prints the line `added #1  review  (due Wed 25 Nov 09:00)`

#### Scenario: Due time keeps its meaning when the time zone changes
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** the user has added `tq add review --due "2026-11-25 09:00"`
- **WHEN** the local time zone changes to UTC+01:00
- **AND** the user runs `tq list`
- **THEN** the due column of the task reads `Wed 25 Nov 07:00`

### Requirement: Default time for date-only input
The system SHALL use 09:00 local time when a due value gives a date but no time of day. When that date is today and 09:00 has already passed, the system SHALL reject `today` and a date written with its year, and SHALL read a weekday name as the same weekday next week and a month and day without a year as the same date next year.

#### Scenario: Date only gets the default time
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due fri`
- **THEN** the task is created with a due time of Friday at 09:00

#### Scenario: Today with the default time already passed
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add review --due today`
- **THEN** no task is created
- **AND** the command prints an error saying 09:00 has passed and a time is needed, and exits with a non-zero status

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
- **AND** the command prints an error saying 09:00 has passed and a time is needed, and exits with a non-zero status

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
- **AND** the command prints an error listing the accepted due formats and exits with a non-zero status

#### Scenario: Hour and pm as separate words
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add call --due 5 pm`
- **THEN** a task titled "call" is created with a due time of today at 17:00

#### Scenario: Weekday with minutes and pm as separate words
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due fri 5:30 pm`
- **THEN** the task is created with a due time of Friday at 17:30

### Requirement: Reject ambiguous numeric dates
The system SHALL reject a numeric date whose day and month order cannot be known (such as `3/4`, `03.04.2026` or `11-25`), and SHALL NOT write anything to storage. The error SHALL suggest an unambiguous form.

#### Scenario: Slash date with unknown order
- **WHEN** the user runs `tq add review --due 3/4 10:00`
- **THEN** no task is created
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with a non-zero status

#### Scenario: Dotted date with unknown order
- **WHEN** the user runs `tq add review --due 03.04.2026`
- **THEN** no task is created
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with a non-zero status

#### Scenario: Month-first dashed date
- **WHEN** the user runs `tq add review --due 11-25`
- **THEN** no task is created
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with a non-zero status

## ADDED Requirements

### Requirement: A repeated due option keeps the last value
The system SHALL use the value of the last `--due` option when `add` is given more than one; an earlier value is not checked.

#### Scenario: Second due option wins
- **WHEN** the user runs `tq add call --due tomorrow 9am --due +1h`
- **THEN** a task titled "call" is created with a due time one hour after the current time

#### Scenario: Unreadable first due option is not checked
- **WHEN** the user runs `tq add call --due blah --due +1h`
- **THEN** a task titled "call" is created with a due time one hour after the current time

### Requirement: A due value may start with a dash
The system SHALL read a word after `--due` that starts with a dash followed by a digit as part of the due value, not as an option, and SHALL reject such a due value like any other unrecognized one.

#### Scenario: Due value starting with a dash
- **WHEN** the user runs `tq add call --due -1h`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted due formats and exits with status 1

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
The system SHALL refuse a due value whose local due time is on or after 31 December 9999, an offset of any size included, with an error that quotes the value, says it is too far in the future and names the limit, and SHALL NOT write anything to storage.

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

### Requirement: Titles that start with a dash
The system SHALL read a word that starts with a dash followed by a digit, and is not part of a due value, as a title word. Any other word that starts with a single dash and is not an option of `add` SHALL be a title word only after `--`; without it the system SHALL refuse the command with a usage error that also says to write `--` before the title, and SHALL NOT write anything to storage.

#### Scenario: Title starting with a negative number
- **WHEN** the user runs `tq add -5 degrees outside`
- **THEN** a task titled "-5 degrees outside" is created

#### Scenario: Title starting with a dash after the separator
- **WHEN** the user runs `tq add -- -x marks the spot`
- **THEN** a task titled "-x marks the spot" is created

#### Scenario: Title starting with a dash without the separator
- **WHEN** the user runs `tq add -x marks the spot`
- **THEN** no task is created
- **AND** the command prints a usage error with the line `tq add: if '-x' is part of the title, write -- before the title words.` and exits with status 2

### Requirement: Control characters in a title become spaces
The system SHALL replace each control character in a title (the characters U+0000 to U+001F and U+007F to U+009F: tab, line break and the rest) with a space before the title is trimmed and stored, whether the title comes from the command line or from the prompt.

#### Scenario: Tab in a title
- **WHEN** the user runs `tq add` with the single title word `a`, a tab, `b`
- **THEN** a task titled "a b" is created

#### Scenario: Line break inside a quoted title
- **WHEN** the user runs `tq add` with the single title word `call`, a line break, `mom`
- **THEN** a task titled "call mom" is created

#### Scenario: Control character typed at the prompt
- **WHEN** the user runs `tq add` with no title words and enters `x`, the control character Ctrl-A, `y` at the "Title:" prompt
- **THEN** a task titled "x y" is created

### Requirement: Options of add are written in full
The system SHALL accept the options of `add` only as written in full (`--due`, `--priority`, `-p`), and SHALL refuse any other word starting with `--` before the `--` separator, an abbreviation of an option included, with a usage error naming that word and a non-zero exit status, without writing anything to storage.

#### Scenario: Abbreviated option refused by add
- **WHEN** the user runs `tq add report --pri high`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--pri` and exits with status 2

#### Scenario: Unknown long option refused by add
- **WHEN** the user runs `tq add --urgent call`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--urgent` and exits with status 2
