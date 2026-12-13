Feature: Due expressions
  A user writes a due time the way they would say it: day words, month names,
  12-hour times, spelled-out offsets, in any letter case, without quotes. Every
  command that reads a due expression reads it the same way.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: An absolute date and time

  Scenario: Future absolute due time
    Given the local date is Tuesday 24 November 2026
    And no task has been added yet
    When the user runs `tq add write report --due "2026-11-25 09:00"`
    Then the task is created with a due time of 2026-11-25 09:00 local time
    And the command prints the line `added #1  write report  (due Wed 25 Nov 09:00)`

  # Requirement: A relative offset

  Scenario: Offset in hours
    When the user runs `tq add call dentist --due +2h`
    Then the task is created with a due time two hours after the current time

  Scenario: Zero offset
    When the user runs `tq add call dentist --due +0m`
    Then no task is created
    And the command prints an error that ends with `is in the past or now. It must be in the future.` and exits with status 1

  # Requirement: A time of day alone

  Scenario: Time of day later today
    Given the local time is 08:00
    When the user runs `tq add stand-up --due 09:00`
    Then the task is created with a due time of today at 09:00

  Scenario: Time of day already passed today
    Given the local time is 10:00
    When the user runs `tq add stand-up --due 09:00`
    Then the task is created with a due time of tomorrow at 09:00
    And the command does not report an error

  Scenario: Time of day equal to now
    Given the local time is 09:00
    When the user runs `tq add stand-up --due 09:00`
    Then the task is created with a due time of tomorrow at 09:00

  # Requirement: A due time must be in the future

  Scenario: Explicit past date
    When the user runs `tq add write report --due "2020-01-01 09:00"`
    Then no task is created
    And the command prints the error `tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.` and exits with status 1

  Scenario: Today with a time already passed
    Given the local time is 10:00
    When the user runs `tq add review --due today 8am`
    Then no task is created
    And the command prints an error that ends with `is in the past or now. It must be in the future.` and exits with status 1

  Scenario: Past date without a time of day
    When the user runs `tq add write report --due 2020-01-01`
    Then no task is created
    And the command prints the error `tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.` and exits with status 1

  # Requirement: A due expression in no accepted form is refused with the forms listed

  Scenario: Free-text due time
    When the user runs `tq add write report --due blah blah`
    Then no task is created
    And the command prints an error listing the accepted forms and exits with status 1

  Scenario: Year-first date with a trailing dot is in no accepted form
    When the user runs `tq add review --due 2027.01.31.`
    Then no task is created
    And the command prints an error that starts `tq: Unrecognized due time '2027.01.31.'.` and names the form `YYYY.MM.DD HH:MM`
    And exits with status 1

  Scenario: Year-first date with spaces after its dots is in no accepted form
    When the user runs `tq add review --due 2027. 01. 31`
    Then no task is created
    And the command prints an error that starts `tq: Unrecognized due time '2027. 01. 31'.`
    And exits with status 1

  Scenario: Year-first date with mixed separators is in no accepted form
    When the user runs `tq add review --due "2027.03-05 14:00"`
    Then no task is created
    And the command prints an error that starts `tq: Unrecognized due time '2027.03-05 14:00'.` and lists the accepted forms
    And exits with status 1

  Scenario: Year-first date with a three-digit part is in no accepted form
    When the user runs `tq add review --due 2027-001-31`
    Then no task is created
    And the command prints an error that starts `tq: Unrecognized due time '2027-001-31'.` and lists the accepted forms
    And exits with status 1

  Scenario: Year-first date with only a year and a month is in no accepted form
    When the user runs `tq add review --due 2027-1`
    Then no task is created
    And the command prints an error that starts `tq: Unrecognized due time '2027-1'.` and lists the accepted forms
    And exits with status 1

  Scenario: Time with a one-digit minute is in no accepted form
    When the user runs `tq add call --due "2027-03-05 9:5"`
    Then no task is created
    And the command prints an error that starts `tq: Unrecognized due time '2027-03-05 9:5'.` and lists the accepted forms
    And exits with status 1

  Scenario: The accepted forms say leading zeros are optional
    When the user runs `tq add review --due blah`
    Then the command prints an error that contains `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00)`
    And exits with status 1

  # Requirement: Named days as dates

  Scenario: Tomorrow with a time
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add stand-up --due tomorrow 9am`
    Then the task is created with a due time of Wednesday at 09:00

  Scenario: Weekday later this week
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add review --due fri 17:30`
    Then the task is created with a due time of Friday at 17:30 of the same week

  Scenario: Full weekday name
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add review --due Friday 5pm`
    Then the task is created with a due time of Friday at 17:00 of the same week

  # Requirement: Weekday resolves to the next future occurrence

  Scenario: Same weekday still ahead today
    Given the local time is 08:00 on a Monday
    When the user runs `tq add review --due mon 5pm`
    Then the task is created with a due time of today at 17:00

  Scenario: Same weekday already passed today
    Given the local time is 18:00 on a Monday
    When the user runs `tq add review --due mon 5pm`
    Then the task is created with a due time of next Monday at 17:00
    And the command does not report an error

  # Requirement: Default time for date-only input

  Scenario: Date only gets the default time
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add review --due fri`
    Then the task is created with a due time of Friday at 09:00

  Scenario: Today with the default time already passed
    Given the local time is 10:00
    When the user runs `tq add review --due today`
    Then no task is created
    And the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due today 17:00.`
    And exits with status 1

  Scenario: Today at exactly the default time
    Given the local time is 09:00
    When the user runs `tq add review --due today`
    Then no task is created
    And the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due today 17:00.`
    And exits with status 1

  Scenario: Today's weekday without a time after the default time
    Given the local date is Monday 23 November 2026
    And the local time is now 10:00
    When the user runs `tq add review --due mon`
    Then the task is created with a due time of Monday 30 November 2026 at 09:00

  Scenario: Today's month and day without a time after the default time
    Given the local date is Tuesday 24 November 2026
    And the local time is now 10:00
    When the user runs `tq add review --due nov 24`
    Then the task is created with a due time of 24 November 2027 at 09:00

  Scenario: Today's full date without a time after the default time
    Given the local date is Tuesday 24 November 2026
    And the local time is now 10:00
    When the user runs `tq add review --due 2026-11-24`
    Then no task is created
    And the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due 2026-11-24 17:00.`
    And exits with status 1

  Scenario: Leap day given on a leap day after its default time
    Given the local date is Tuesday 29 February 2028
    And the local time is now 10:00
    When the user runs `tq add leap --due feb 29`
    Then the task is created with a due time of 29 February 2032 at 09:00

  # Requirement: Month-name dates

  Scenario: Month name before the day
    Given the local date is 24 November 2026
    When the user runs `tq add taxes --due dec 15 10:00`
    Then the task is created with a due time of 15 December 2026 at 10:00

  Scenario: Day before the month name
    Given the local date is 24 November 2026
    When the user runs `tq add taxes --due 15 Dec 10:00`
    Then the task is created with a due time of 15 December 2026 at 10:00

  Scenario: Month and day already passed this year
    Given the local date is 24 November 2026
    When the user runs `tq add gym --due jan 5`
    Then the task is created with a due time of 5 January 2027 at 09:00

  Scenario: Month name with an explicit year
    Given the local date is 24 November 2026
    When the user runs `tq add visa --due mar 3 2028 14:00`
    Then the task is created with a due time of 3 March 2028 at 14:00

  Scenario: Leap day without a year
    Given the local date is 24 November 2026
    When the user runs `tq add leap --due feb 29`
    Then the task is created with a due time of 29 February 2028 at 09:00

  Scenario: Month-name date in a year without that day refused
    When the user runs `tq add leap --due feb 29 2027`
    Then no task is created
    And the command prints an error that starts `tq: 'feb 29 2027' is not a real date and time.` and lists the accepted forms
    And exits with status 1

  Scenario: Month-name date that never exists refused
    When the user runs `tq add leap --due feb 30`
    Then no task is created
    And the command prints an error that starts `tq: 'feb 30' is not a real date and time.` and lists the accepted forms
    And exits with status 1

  # Requirement: Additional numeric date and separator forms

  Scenario: Slash separated year-first date
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add visa --due "2027/03/05 14:00"`
    Then the task is created with a due time of 5 March 2027 at 14:00

  Scenario: T separator between date and time
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add visa --due 2027-03-05T14:00`
    Then the task is created with a due time of 5 March 2027 at 14:00

  Scenario: One-digit hour
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add visa --due "2027-03-05 9:30"`
    Then the task is created with a due time of 5 March 2027 at 09:30

  Scenario: Dot separated year-first date
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add visa --due "2027.03.05 14:00"`
    Then the task is created with a due time of 5 March 2027 at 14:00

  Scenario: Dot separated year-first date joined to its time by T
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add visa --due 2027.03.05T14:00`
    Then the task is created with a due time of 5 March 2027 at 14:00

  Scenario: Dot separated year-first date without a time
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add review --due 2027.01.31`
    Then the task is created with a due time of 31 January 2027 at 09:00

  Scenario: Year-first date with a one-digit month and day
    Given the local date is Tuesday 24 November 2026
    When the user runs each of `tq add review --due 2027.1.31`, `tq add review --due 2027-1-31` and `tq add review --due 2027/1/31`
    Then each creates a task with a due time of 31 January 2027 at 09:00

  Scenario: Year-first date with mixed digit widths
    Given the local date is Tuesday 24 November 2026
    When the user runs each of `tq add visa --due 2027-01-5` and `tq add visa --due 2027-1-05`
    Then each creates a task with a due time of 5 January 2027 at 09:00

  Scenario: Year-first date with one-digit parts and a time after a space
    Given the local date is Tuesday 24 November 2026
    When the user runs each of `tq add visa --due "2027/1/31 09:00"` and `tq add visa --due "2027.1.31 9:00"`
    Then each creates a task with a due time of 31 January 2027 at 09:00

  Scenario: One-digit year-first date joined to its time by T
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add visa --due 2027-3-5T9:30`
    Then the task is created with a due time of 5 March 2027 at 09:30

  # Requirement: 12-hour and named times of day

  Scenario: Afternoon time with minutes
    Given the local time is 08:00
    When the user runs `tq add call --due 5:30pm`
    Then the task is created with a due time of today at 17:30

  Scenario: Twelve am means midnight
    Given the local time is 08:00
    When the user runs `tq add backup --due 12am`
    Then the task is created with a due time of tomorrow at 00:00

  Scenario: Twelve pm means noon
    Given the local time is 08:00
    When the user runs `tq add lunch --due 12pm`
    Then the task is created with a due time of today at 12:00

  Scenario: Noon as a word
    Given the local time is 08:00
    When the user runs `tq add lunch --due noon`
    Then the task is created with a due time of today at 12:00

  Scenario: Midnight as a word
    Given the local time is 08:00
    When the user runs `tq add backup --due midnight`
    Then the task is created with a due time of tomorrow at 00:00

  Scenario: Bare hour rejected
    When the user runs `tq add call --due 9`
    Then no task is created
    And the command prints an error listing the accepted forms and exits with status 1

  Scenario: Hour and pm as separate words
    Given the local time is 08:00
    When the user runs `tq add call --due 5 pm`
    Then a task titled "call" is created with a due time of today at 17:00

  Scenario: Weekday with minutes and pm as separate words
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add review --due fri 5:30 pm`
    Then the task is created with a due time of Friday at 17:30

  # Requirement: Combined and spelled-out offsets

  Scenario: Hours and minutes combined
    When the user runs `tq add call --due +1h30m`
    Then the task is created with a due time ninety minutes after the current time

  Scenario: Weeks
    When the user runs `tq add review --due +1w`
    Then the task is created with a due time seven days after the current time

  Scenario: Spelled-out offset
    When the user runs `tq add call --due in 2 hours`
    Then the task is created with a due time two hours after the current time

  # Requirement: Forgiving input shape

  Scenario: Mixed case and extra spaces
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add review --due "  TOMORROW    9AM "`
    Then the task is created with a due time of Wednesday at 09:00

  Scenario: Filler word at
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add review --due tomorrow at 9am`
    Then the task is created with a due time of Wednesday at 09:00

  Scenario: Compact joiner
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add review --due fri@5pm`
    Then the task is created with a due time of Friday at 17:00

  # Requirement: Refuse numeric dates that do not start with a four-digit year

  Scenario: Slash date with unknown order
    When the user runs `tq add review --due 3/4 10:00`
    Then no task is created
    And the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with status 1

  Scenario: Dotted date with unknown order
    When the user runs `tq add review --due 03.04.2026`
    Then no task is created
    And the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with status 1

  Scenario: Month-first dashed date
    When the user runs `tq add review --due 11-25`
    Then no task is created
    And the command prints an error suggesting `YYYY-MM-DD` or a month name and exits with status 1

  Scenario: Day above twelve in a numeric date refused
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add review --due 25/11 10:00`
    Then no task is created
    And standard error is the line `tq: '25/11' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.`
    And the command exits with status 1

  Scenario: Two-digit year first refused
    When the user runs `tq add review --due 26-11-25`
    Then no task is created
    And the command prints an error that starts `tq: '26-11-25' is refused: a numeric date must start with a four-digit year.` and exits with status 1

  Scenario: Refusal example moves to the next year on 31 January
    Given the local date is Sunday 31 January 2027
    When the user runs `tq add review --due 3/4`
    Then no task is created
    And standard error is the line `tq: '3/4' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2028-01-31 or jan 31.`
    And the command exits with status 1

  # Requirement: A time skipped by a daylight-saving change moves forward

  Scenario: Due time in the daylight-saving gap
    Given the local time zone is Europe/Berlin
    And the local date is Tuesday 24 November 2026
    And no task has been added yet
    When the user runs `tq add call --due 2027-03-28 02:30`
    Then the task is created with a due time of 28 March 2027 at 03:30 local time
    And the command prints the line `added #1  call  (due Sun 28 Mar 2027 03:30)`

  # Requirement: Due times end before 31 December 9999

  Scenario: Last day of year 9999 refused
    When the user runs `tq add far --due 9999-12-31 23:59`
    Then no task is created
    And the command prints `tq: '9999-12-31 23:59' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

  Scenario: First minute of 31 December 9999 refused
    When the user runs `tq add far --due 9999-12-31 00:00`
    Then no task is created
    And the command prints `tq: '9999-12-31 00:00' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

  Scenario: Huge offset refused
    When the user runs `tq add far --due +99999999d`
    Then no task is created
    And the command prints `tq: '+99999999d' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

  Scenario: Day before the limit accepted
    Given no task has been added yet
    When the user runs `tq add far --due 9999-12-30 23:59`
    Then the command prints the line `added #1  far  (due Thu 30 Dec 9999 23:59)`

  # Requirement: A date or time outside the calendar or the clock lists the accepted forms

  Scenario: Hour outside the clock refused with the accepted forms
    When the user runs each of `tq add call --due 13 pm` and `tq add call --due 0 am`
    Then each prints an error that starts `tq: '<value>' is not a real date and time.`, with `<value>` being `13 pm` and `0 am` respectively, and lists the accepted forms
    And each exits with status 1
    And `tq list` prints `No tasks.`

  Scenario: Day outside the calendar refused with the accepted forms
    When the user runs `tq add call --due 2026-02-30 10:00`
    Then the command prints an error that starts `tq: '2026-02-30 10:00' is not a real date and time.` and lists the accepted forms
    And exits with status 1
    And `tq list` prints `No tasks.`

  Scenario: Impossible calendar value
    When the user runs `tq add write report --due "2026-13-45 25:99"`
    Then no task is created
    And the command prints an error that starts `tq: '2026-13-45 25:99' is not a real date and time.` and lists the accepted forms
    And exits with status 1

  Scenario: One-digit date outside the calendar refused with the accepted forms
    When the user runs each of `tq add call --due 2027-2-30`, `tq add call --due 2027-13-1`, `tq add call --due 2027-0-5` and `tq add call --due 2027-1-0`
    Then each prints an error that starts `tq: '<value>' is not a real date and time.`, with `<value>` being `2027-2-30`, `2027-13-1`, `2027-0-5` and `2027-1-0` respectively, and lists the accepted forms
    And each exits with status 1
    And `tq list` prints `No tasks.`

  # Requirement: How a due time is written

  Scenario: Confirmation uses local time
    Given the local date is Tuesday 24 November 2026
    And the local time zone is UTC+03:00
    And no task has been added yet
    When the user runs `tq add review --due "2026-11-25 09:00"`
    Then the command prints the line `added #1  review  (due Wed 25 Nov 09:00)`

  # Requirement: A time repeated by a daylight-saving change means its first instant

  Scenario: Due time in the daylight-saving overlap
    Given the local time zone is Europe/Berlin
    And the local date is Tuesday 24 November 2026
    And the user has added `tq add call --due 2027-10-31 02:30`
    When the local time zone changes to UTC+00:00
    And the user runs `tq list`
    Then the due column of the task reads `Sun 31 Oct 2027 00:30`

  # Requirement: An unknown time zone is reported

  Scenario: Unknown time zone warned about
    Given `TZ` is set to `Nowhere/Land`
    And the current time is 2026-11-24 08:00 UTC
    When the user runs `tq when 2026-11-25 09:00`
    Then standard error is the line `tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.`
    And the command prints `Wed 25 Nov 09:00` and exits with status 0

  Scenario: Unknown time zone warned about before an error
    Given `TZ` is set to `Nowhere/Land`
    When the user runs `tq when blah`
    Then the first line of standard error is the line `tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.`
    And the second line of standard error starts with `tq: Unrecognized due time 'blah'.`
    And standard output is empty
    And the command exits with status 1

  Scenario: Time zone written as an offset rule is not warned about
    Given `TZ` is set to `UTC-3`, the rule for three hours ahead of UTC
    And the current time is 2026-11-24 08:00 UTC
    When the user runs `tq when +1h`
    Then the command prints `Tue 24 Nov 12:00` and exits with status 0
    And nothing is written to standard error
