Feature: Flexible due input
  A user writes a due time the way they would say it: day words, month names,
  12-hour times, spelled-out offsets, in any letter case, without quotes.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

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

  Scenario: Example of a time without title words
    Given the local time is 10:00
    When the user runs `tq add --due today`
    Then the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00.`
    And the command does not print the `Title:` prompt
    And exits with status 1

  Scenario: Example of a time quotes a title word
    Given the local time is 10:00
    When the user runs `tq add "call mom & dad" --due today`
    Then the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add 'call mom & dad' --due today 17:00.`
    And exits with status 1

  Scenario: Example of a time puts a dash title word after the separator
    Given the local time is 10:00
    When the user runs `tq add --due today -- -x go`
    Then the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00 -- -x go.`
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

  # Requirement: Additional numeric date and separator forms

  Scenario: Slash separated year-first date
    When the user runs `tq add visa --due "2027/03/05 14:00"`
    Then the task is created with a due time of 5 March 2027 at 14:00

  Scenario: T separator between date and time
    When the user runs `tq add visa --due 2027-03-05T14:00`
    Then the task is created with a due time of 5 March 2027 at 14:00

  Scenario: One-digit hour
    When the user runs `tq add visa --due "2027-03-05 9:30"`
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

  Scenario: Bare hour rejected
    When the user runs `tq add call --due 9`
    Then no task is created
    And the command prints an error listing the accepted due formats
    And the command exits with a non-zero status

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

  # Requirement: Reject ambiguous numeric dates

  Scenario: Slash date with unknown order
    When the user runs `tq add review --due 3/4 10:00`
    Then no task is created
    And the command prints an error suggesting YYYY-MM-DD or a month name
    And the command exits with a non-zero status

  Scenario: Dotted date with unknown order
    When the user runs `tq add review --due 03.04.2026`
    Then no task is created
    And the command prints an error suggesting YYYY-MM-DD or a month name
    And the command exits with a non-zero status

  Scenario: Month-first dashed date
    When the user runs `tq add review --due 11-25`
    Then no task is created
    And the command prints an error suggesting YYYY-MM-DD or a month name
    And the command exits with a non-zero status

  # Requirement: Due value spanning several words

  Scenario: Due words after the title
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add call dentist --due tomorrow 9am`
    Then a task titled "call dentist" is created with a due time of Wednesday at 09:00

  Scenario: Due words before the title with a separator
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add --due tomorrow 9am -- call dentist`
    Then a task titled "call dentist" is created with a due time of Wednesday at 09:00

  Scenario: Due words before the title without a separator
    When the user runs `tq add --due tomorrow 9am call dentist`
    Then no task is created
    And the command prints an error mentioning the -- separator
    And the command exits with a non-zero status

  # Requirement: Confirmation names the interpreted due time

  Scenario: Weekday and date shown
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add review --due fri 5pm`
    Then the confirmation line shows the due time as `Fri 27 Nov 17:00`

  Scenario: Confirmation shows the year when it is not the current year
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add visa --due "2027-03-05 14:00"`
    Then the confirmation line shows the due time as `Fri 5 Mar 2027 14:00`
