Feature: Duplicate tasks
  A user who gives dup a task ID adds a new active task with the same title and priority.

  # Requirement: Duplicate a task

  Scenario: Duplicate a task with a new due time
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call dentist -p high --due today 09:00`
    When the user runs `tq dup 1 --due tomorrow 09:00`
    Then the command prints the line `added #2  call dentist  [high]  (due Wed 25 Nov 09:00)`
    And the command exits with status 0
    And `tq list` prints the lines `#1  high  Tue 24 Nov 09:00  call dentist` and `#2  high  Wed 25 Nov 09:00  call dentist`

  Scenario: Duplicate a done task
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add water plants`
    And the user has run `tq done 1`
    When the user runs `tq dup 1 --due +1d`
    Then the command prints the line `added #2  water plants  (due Wed 25 Nov 08:00)`
    And `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  water plants`
    And `tq list` prints exactly the line `#2  -  Wed 25 Nov 08:00  water plants`

  Scenario: Duplicate a task in the bin
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add water plants`
    And the user has run `tq rm 1`
    When the user runs `tq dup 1`
    Then the command prints the line `added #2  water plants`
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  water plants`
    And `tq list` prints exactly the line `#2  -  -  water plants`

  Scenario: Unknown ID refused by dup
    When the user runs `tq dup 7`
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1
    And `tq list` prints `No tasks.`

  Scenario: ID 0 is an unknown ID for dup
    When the user runs `tq dup 0`
    Then the command prints `tq: There is no task #0.` and exits with status 1
    And `tq list` prints `No tasks.`

  Scenario: An ID with leading zeros is named without them by dup
    When the user runs `tq dup 007`
    Then the command prints `tq: There is no task #7.` and exits with status 1
    And `tq list` prints `No tasks.`

  Scenario: A very long ID is an unknown ID for dup
    Given the user has added `tq add first`
    When the user runs `tq dup 99999999999999999999`
    Then the command prints an error saying there is no task #99999999999999999999 and exits with status 1
    And `tq list` prints exactly the line `#1  -  -  first`

  Scenario: An ID of thousands of digits is an unknown ID for dup
    Given the user has added `tq add first`
    When the user runs `tq dup` with the ID made of `1234567890` written 440 times (4400 digits)
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list` prints exactly the line `#1  -  -  first`

  Scenario: Dup command line refused
    Given the user has added `tq add buy milk`
    When the user runs each of `tq dup`, `tq dup 1 2`, `tq dup x`, `tq dup 1 -p low` and `tq dup 1 --due`
    Then each prints a usage error and exits with status 2
    And `tq list` prints exactly the line `#1  -  -  buy milk`

  Scenario: Help for the dup command stores nothing
    When the user runs `tq dup --help`
    Then standard output starts with `usage: tq dup`
    And the command exits with status 0
    And `tq list` prints `No tasks.`

  # Requirement: A copy's due time is read as add reads it

  Scenario: Duplicate a task without a due time
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk --due today 09:00`
    When the user runs `tq dup "#1"`
    Then the command prints the line `added #2  buy milk`
    And `tq dup 1 --due NONE` prints the line `added #3  buy milk`

  Scenario: Dup to a time that has passed refused
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    When the user runs `tq dup 1 --due "2020-01-01 09:00"`
    Then the command prints an error saying the due time is in the past and exits with status 1
    And `tq list` prints exactly the line `#1  -  -  buy milk`

  Scenario: Dup to an unrecognized time refused
    Given the user has added `tq add buy milk`
    When the user runs `tq dup 1 --due blah`
    Then the command prints an error listing the accepted forms and exits with status 1
    And `tq list` prints exactly the line `#1  -  -  buy milk`

  Scenario: Dup to a day whose default time has passed
    Given the local date is Tuesday 24 November 2026
    And the local time is now 10:00
    And the user has added `tq add buy milk`
    When the user runs `tq dup 1 --due today`
    Then standard error is the line `tq: Today at 09:00 has already passed. Give a time, for example: tq dup 1 --due today 17:00.`
    And the command exits with status 1
    And `tq list` prints exactly the line `#1  -  -  buy milk`

  Scenario: A repeated due option keeps the last value in dup
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    When the user runs `tq dup 1 --due blah --due +1h`
    Then the command prints the line `added #2  first  (due Tue 24 Nov 09:00)`
    And the command exits with status 0

  Scenario: The example of a time names the ID as a number in dup
    Given the local date is Tuesday 24 November 2026
    And the local time is now 10:00
    And the user has added `tq add buy milk`
    When the user runs `tq dup "#01" --due today`
    Then standard error is the line `tq: Today at 09:00 has already passed. Give a time, for example: tq dup 1 --due today 17:00.`
    And the command exits with status 1
    And `tq list` prints exactly the line `#1  -  -  buy milk`

  # Requirement: Dup gives no title advice for words after a due time

  Scenario: Dup to a due time followed by other words
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    When the user runs `tq dup 1 --due fri 5pm call`
    Then the command prints an error listing the accepted forms that ends with `Only 'fri 5pm' reads as a due time.`
    And the command exits with status 1
    And `tq list` prints exactly the line `#1  -  -  buy milk`
