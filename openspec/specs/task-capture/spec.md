# task-capture Specification

## Purpose

Lets a user capture a task from the command line, optionally scheduled for a due time, with minimal typing and with stored data that survives crashes and interrupts.

## Requirements

### Requirement: Add a task from the command line
The system SHALL provide an `add` command that creates a task whose title is the words given after the command, joined by single spaces, without requiring the title to be quoted. It SHALL confirm the new task with one line: `added #<id>  <title>`, followed by the priority as task-priority says, followed by `  (due <due time>)` when the task has a due time.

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

### Requirement: Ask for a missing title
The system SHALL prompt for the title when `add` is run with no title words, and SHALL read the entered line as the title without any shell interpretation. The prompt is written as program-help says for prompts.

#### Scenario: Title entered at the prompt
- **WHEN** the user runs `tq add` with no title words and enters `call mom & dad` at the "Title:" prompt
- **THEN** a task titled "call mom & dad" is created

### Requirement: Reject an empty title
The system SHALL reject a task whose title is empty after trimming whitespace, whether the title comes from the command line or from the prompt, with an error saying a title is required and a non-zero exit status, and SHALL NOT write anything to storage in that case. Title words that hold only whitespace are refused at once, without asking for a title.

#### Scenario: Prompt answered with an empty line
- **WHEN** the user runs `tq add` and submits an empty or whitespace-only line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

#### Scenario: Only options given
- **WHEN** the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

#### Scenario: Whitespace-only title argument
- **WHEN** the user runs `tq add "   "`
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status
- **AND** the command does not print the `Title:` prompt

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

### Requirement: Reject unrecognized due formats
The system SHALL reject a `--due` value that matches none of the accepted forms, with an error that lists the accepted forms, and SHALL NOT write anything to storage.

#### Scenario: Free-text due time
- **WHEN** the user runs `tq add write report --due blah blah`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted due formats and exits with a non-zero status

#### Scenario: Impossible calendar value
- **WHEN** the user runs `tq add write report --due "2026-13-45 25:99"`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted due formats and exits with status 1

### Requirement: Task identifiers are never reused
The system SHALL assign each task an integer ID that is greater than every ID previously assigned, including the IDs of removed tasks, whether they are still in the bin or were erased by `purge`.

#### Scenario: Sequential IDs
- **WHEN** the user adds two tasks one after the other
- **THEN** the first is assigned an ID and the second is assigned a strictly larger ID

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

### Requirement: Stored tasks survive interrupts and crashes
The system SHALL persist each task so that an interrupted or crashing command leaves either the complete task or no trace of it, never a partial record. Two `add` commands run at the same time SHALL both store their task, each with its own ID, and on the first run the system SHALL create the data location.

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
The system SHALL use 09:00 local time when a due value gives a date but no time of day. When that date is today and 09:00 has already passed, the system SHALL reject `today` and a date written with its year, with the example of a time that "The example of a time is a whole add command" gives, and SHALL read a weekday name as the same weekday next week and a month and day without a year as the same date next year.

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
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with a non-zero status

#### Scenario: Month-first dashed date
- **WHEN** the user runs `tq add review --due 11-25`
- **THEN** no task is created
- **AND** the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with a non-zero status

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
The system SHALL accept the options of `add` only as written in full (`--due`, `--priority`, `-p`), besides `--help` as program-help says, and SHALL refuse any other word starting with `--` before the `--` separator, an abbreviation of an option included, with a usage error naming that word and a non-zero exit status, without writing anything to storage.

#### Scenario: Abbreviated option refused by add
- **WHEN** the user runs `tq add report --pri high`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--pri` and exits with status 2

#### Scenario: Unknown long option refused by add
- **WHEN** the user runs `tq add --urgent call`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--urgent` and exits with status 2

### Requirement: A priority attached to its option is a dash word
The system SHALL treat a priority written attached to `-p`, such as `-p3`, `-phigh`, `-p=high` or `-pp`, as a word that starts with a dash, refused as "Titles that start with a dash" says; a priority is written after a space, as `-p high`, and the usage error SHALL end with the line `tq add: for a priority, write -p high (with a space).`

#### Scenario: Attached priority forms refused
- **WHEN** the user runs each of `tq add call mom -p3`, `tq add call mom -phigh`, `tq add call mom -p=high` and `tq add call mom -pp`
- **THEN** each prints a usage error with the line `tq add: if '<word>' is part of the title, write -- before the title words.`, with `<word>` the attached form, followed by the last line `tq add: for a priority, write -p high (with a space).`, and exits with status 2
- **AND** `tq list` prints `No tasks.`

### Requirement: Tasks are kept in the data location
The data location SHALL be the folder `tq` in the folder that `XDG_DATA_HOME` names, when that variable holds an absolute path, and otherwise the folder `.local/share/tq` in the user's home folder (when `XDG_DATA_HOME` is not set, empty or a relative path). The system SHALL keep the tasks in the task database, the file `tq.db` in the data location. A task database file that exists but is empty SHALL be used as a new task database.

#### Scenario: Tasks kept in the folder XDG_DATA_HOME names
- **GIVEN** `XDG_DATA_HOME` is set to an absolute path of an empty folder
- **WHEN** the user runs `tq add first task`
- **THEN** the file `tq/tq.db` exists in that folder
- **AND** `tq list` prints the line `#1  -  -  first task`

#### Scenario: Unset XDG_DATA_HOME uses the home folder
- **GIVEN** `XDG_DATA_HOME` is not set
- **AND** the home folder holds no `.local` folder
- **WHEN** the user runs `tq add first task`
- **THEN** the file `.local/share/tq/tq.db` exists in the home folder
- **AND** `tq list` prints the line `#1  -  -  first task`

#### Scenario: Empty XDG_DATA_HOME ignored
- **GIVEN** `XDG_DATA_HOME` is set to the empty value
- **AND** the home folder holds no `.local` folder
- **WHEN** the user runs `tq add first task`
- **THEN** the file `.local/share/tq/tq.db` exists in the home folder
- **AND** `tq list` prints the line `#1  -  -  first task`

#### Scenario: Relative XDG_DATA_HOME ignored
- **GIVEN** `XDG_DATA_HOME` is set to the relative path `data`
- **AND** the home folder holds no `.local` folder
- **WHEN** the user runs `tq add first task`
- **THEN** the file `.local/share/tq/tq.db` exists in the home folder
- **AND** no folder `data` is created in the current folder
- **AND** `tq list` prints the line `#1  -  -  first task`

#### Scenario: Empty database file used as a new database
- **GIVEN** the task database file exists and is empty
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints `added #1  first task` and exits with status 0
- **AND** `tq list` prints the line `#1  -  -  first task`

### Requirement: An ended or interrupted title prompt stores nothing
When the input ends at the title prompt before a title is entered (Ctrl-D), the system SHALL end the prompt's line, print the error `tq: A title is required.`, exit with status 1 and store nothing. When the user presses Ctrl-C at the prompt, it SHALL store nothing, and exit as program-help says for an interrupt.

#### Scenario: Prompt ended without a title
- **WHEN** the user runs `tq add` with no title words and ends the input at the "Title:" prompt without typing
- **THEN** standard error is `Title: `, a line end, and the line `tq: A title is required.`
- **AND** the command exits with status 1
- **AND** `tq list` prints `No tasks.`

### Requirement: Mistakes are reported before the title prompt
Before `add` asks for a title, the system SHALL check the due value and the priority given to `add`, and SHALL refuse a data location under `/mnt` or one that cannot be entered, as failure-reporting says, and SHALL report such a mistake or refusal without asking. Other failures of the task database are reported after the title is entered.

#### Scenario: Bad due value reported before the title prompt
- **WHEN** the user runs `tq add --due blah` with no title words
- **THEN** the command prints an error listing the accepted due formats and exits with status 1
- **AND** the command does not print the `Title:` prompt

#### Scenario: Bad priority reported before the title prompt
- **WHEN** the user runs `tq add -p urgent` with no title words
- **THEN** the command prints an error listing the accepted priority values and exits with status 1
- **AND** the command does not print the `Title:` prompt

#### Scenario: Windows mount refused before the title prompt
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq add` with no title words
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** the command does not print the `Title:` prompt
- **AND** exits with a non-zero status
- **AND** nothing is created at that location

### Requirement: The example of a time is a whole add command
When `add` refuses a due value that names today without a time because the default time has passed, the error SHALL end with `Give a time, for example: <command>.`, where `<command>` is `tq add`, the title words given on the command line, `--due`, the due words and `17:00`, each word written so that a shell reads it back as the same word (in single quotes where a shell needs them). When a title word starts with a dash, the title words come last instead, after `--`.

#### Scenario: Example of a time without title words
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add --due today`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00.`
- **AND** the command does not print the `Title:` prompt
- **AND** exits with status 1

#### Scenario: Example of a time quotes a title word
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add "call mom & dad" --due today`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add 'call mom & dad' --due today 17:00.`
- **AND** exits with status 1

#### Scenario: Example of a time puts a dash title word after the separator
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add --due today -- -x go`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00 -- -x go.`
- **AND** exits with status 1

### Requirement: A date or time outside the calendar or the clock lists the accepted forms
The system SHALL refuse a due value whose numbers are outside the calendar or the clock (a month past 12, a day past the end of its month, an hour past 23, or past 12 with `am` or `pm`, an hour 0 with `am` or `pm`, a minute past 59), with the error `'<value>' is not a real date and time.` followed by the accepted due formats, a non-zero exit status, and nothing stored. A time skipped by a daylight-saving change is read as "A time skipped by a daylight-saving change moves forward" says.

#### Scenario: Hour outside the clock refused with the accepted forms
- **WHEN** the user runs each of `tq add call --due 13 pm` and `tq add call --due 0 am`
- **THEN** each prints an error that starts `tq: '<value>' is not a real date and time.`, with `<value>` being `13 pm` and `0 am` respectively, and lists the accepted due formats
- **AND** each exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: Day outside the calendar refused with the accepted forms
- **WHEN** the user runs `tq add call --due 2026-02-30 10:00`
- **THEN** the command prints an error that starts `tq: '2026-02-30 10:00' is not a real date and time.` and lists the accepted due formats
- **AND** exits with status 1
- **AND** `tq list` prints `No tasks.`
