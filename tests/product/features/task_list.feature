Feature: Task list
  A user reads back the stored tasks, most urgent first, with due times in
  their own time zone and overdue tasks marked, without changing anything.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: List the stored tasks

  Scenario: Task with every field
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add call dentist -p high --due tomorrow 9am`
    When the user runs `tq list`
    Then the command prints the line `#1  high  Wed 25 Nov 09:00  call dentist`
    And the command exits with status 0

  Scenario: Task with medium priority and no due time
    Given the user has added `tq add buy milk`
    When the user runs `tq list`
    Then the command prints the line `#1  -  -  buy milk`

  Scenario: Title with punctuation printed in full
    Given the user has added the task titled "call mom & dad (urgent!)"
    When the user runs `tq list`
    Then the command prints the line `#1  -  -  call mom & dad (urgent!)`

  # Requirement: Say so when there are no tasks

  Scenario: No tasks stored
    When the user runs `tq list`
    Then the command prints `No tasks.`
    And the command exits with status 0

  # Requirement: Most urgent tasks first

  Scenario: Higher priority first
    Given the user has added `tq add errand -p low`
    And the user has added `tq add report -p high`
    And the user has added `tq add chores`
    When the user runs `tq list`
    Then the tasks are listed in the order "report", "chores", "errand"

  Scenario: Soonest due time first within a priority
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add later --due fri 5pm`
    And the user has added `tq add sooner --due tomorrow 9am`
    When the user runs `tq list`
    Then the tasks are listed in the order "sooner", "later"

  Scenario: Task without a due time after dated tasks of the same priority
    Given the user has added `tq add whenever`
    And the user has added `tq add dated --due fri 5pm`
    When the user runs `tq list`
    Then the tasks are listed in the order "dated", "whenever"

  Scenario: Same priority and due time ordered by ID
    Given the user has added `tq add first --due fri 5pm`
    And the user has added `tq add second --due fri 5pm`
    When the user runs `tq list`
    Then the tasks are listed in the order "first", "second"

  Scenario: Priority outranks due time
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add urgent-later -p high --due fri 5pm`
    And the user has added `tq add soon-medium --due tomorrow 9am`
    When the user runs `tq list`
    Then the tasks are listed in the order "urgent-later", "soon-medium"

  # Requirement: Show due times in local time

  Scenario: Due time in the local time zone
    Given the local date is Tuesday 24 November 2026
    And the local time zone is UTC+03:00
    And the user has added `tq add review --due "2026-11-25 09:00"`
    When the user runs `tq list`
    Then the due column of the task reads `Wed 25 Nov 09:00`

  Scenario: Year shown when it is not the current year
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add visa --due "2027-03-05 14:00"`
    When the user runs `tq list`
    Then the due column of the task reads `Fri 5 Mar 2027 14:00`

  Scenario: Due time keeps its meaning when the time zone changes
    Given the local date is Tuesday 24 November 2026
    And the local time zone is UTC+03:00
    And the user has added `tq add review --due "2026-11-25 09:00"`
    When the local time zone changes to UTC+01:00
    And the user runs `tq list`
    Then the due column of the task reads `Wed 25 Nov 07:00`

  # Requirement: Mark overdue tasks

  Scenario: Past due time marked overdue
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add stand-up --due 09:00`
    And the local time is now 10:00
    When the user runs `tq list`
    Then the command prints the line `#1  -  Tue 24 Nov 09:00 (overdue)  stand-up`

  Scenario: Due time exactly now marked overdue
    Given the user has added `tq add call --due +1h`
    And the local time is now 09:00
    When the user runs `tq list`
    Then the due column of the task ends with `(overdue)`

  Scenario: Future due time not marked
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add review --due tomorrow 9am`
    When the user runs `tq list`
    Then the command prints the line `#1  -  Wed 25 Nov 09:00  review`
    And the output does not contain `overdue`

  Scenario: Task without a due time never overdue
    Given the user has added `tq add buy milk`
    And the local time is now a week later
    When the user runs `tq list`
    Then the command prints the line `#1  -  -  buy milk`
    And the output does not contain `overdue`

  # Requirement: Align the columns

  Scenario: Titles line up
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add a -p high --due fri 5pm`
    And the user has added `tq add b`
    And the user has added `tq add c -p low --due "2027-03-05 14:00"`
    When the user runs `tq list`
    Then every title starts in the same column
    And no line ends with a space

  # Requirement: Listing changes nothing

  Scenario: Listing twice
    Given the user has added `tq add buy milk`
    When the user runs `tq list` twice
    Then both runs print the same output
    And each run prints the line `#1  -  -  buy milk`
    And the stored task is unchanged

  # Requirement: List accepts only a view option

  Scenario: Extra argument rejected
    Given the user has added `tq add buy milk`
    When the user runs `tq list soon`
    Then the command prints a usage error and exits with status 2
    And the command does not print the task list

  Scenario: Both views at once rejected
    Given the user has added `tq add buy milk`
    When the user runs `tq list --done --bin`
    Then the command prints a usage error and exits with status 2
    And the command does not print the task list

  Scenario: Abbreviated view option rejected
    Given the user has added `tq add buy milk`
    When the user runs `tq list --don`
    Then the command prints a usage error naming `--don` and exits with status 2
    And the command does not print the task list

  # Requirement: Done and removed tasks are not listed

  Scenario: Done task hidden from the list
    Given the user has added `tq add buy milk`
    And the user has added `tq add call dentist`
    And the user has run `tq done 1`
    When the user runs `tq list`
    Then the command prints the line `#2  -  -  call dentist`
    And the output does not contain `buy milk`

  Scenario: Removed task hidden from the list
    Given the user has added `tq add buy milk`
    And the user has added `tq add call dentist`
    And the user has run `tq rm 1`
    When the user runs `tq list`
    Then the command prints the line `#2  -  -  call dentist`
    And the output does not contain `buy milk`

  Scenario: Every task done or removed
    Given the user has added `tq add buy milk`
    And the user has added `tq add call dentist`
    And the user has run `tq done 1`
    And the user has run `tq rm 2`
    When the user runs `tq list`
    Then the command prints `No tasks.`

  # Requirement: Show the done tasks

  Scenario: Done view shows the completion time
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add call dentist -p high`
    And the local time is now 10:00
    And the user has run `tq done 1`
    When the user runs `tq list --done`
    Then the command prints the line `#1  high  Tue 24 Nov 10:00  call dentist`

  Scenario: Done view lists the latest first
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the local time is now 09:00
    And the user has run `tq done 1`
    And the local time is now 10:00
    And the user has run `tq done 2`
    When the user runs `tq list --done`
    Then the tasks are listed in the order "second", "first"

  Scenario: Done view lists the highest ID first among tasks done at once
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has added `tq add third`
    And the user has run `tq done 1 3 2`
    When the user runs `tq list --done`
    Then the tasks are listed in the order "third", "second", "first"

  Scenario: Done view titles line up
    Given the user has added `tq add a -p high`
    And the user has added `tq add b`
    And the user has added `tq add c -p low`
    And the user has run `tq done 1 2 3`
    When the user runs `tq list --done`
    Then every title starts in the same column
    And no line ends with a space

  Scenario: Done view is never marked overdue
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add stand-up --due 09:00`
    And the local time is now 10:00
    And the user has run `tq done 1`
    When the user runs `tq list --done`
    Then the command prints the line `#1  -  Tue 24 Nov 10:00  stand-up`
    And the output does not contain `overdue`

  Scenario: Nothing done yet
    Given the user has added `tq add buy milk`
    When the user runs `tq list --done`
    Then the command prints `No done tasks.`
    And the command exits with status 0

  Scenario: Removed done task not in the done view
    Given the user has added `tq add buy milk`
    And the user has run `tq done 1`
    And the user has run `tq rm 1`
    When the user runs `tq list --done`
    Then the command prints `No done tasks.`

  # Requirement: Show the bin

  Scenario: Bin view shows the removal time
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add buy milk`
    And the local time is now 10:00
    And the user has run `tq rm 1`
    When the user runs `tq list --bin`
    Then the command prints the line `#1  -  Tue 24 Nov 10:00  buy milk`

  Scenario: Bin view marks a done task
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add buy milk`
    And the user has run `tq done 1`
    And the local time is now 10:00
    And the user has run `tq rm 1`
    When the user runs `tq list --bin`
    Then the command prints the line `#1  -  Tue 24 Nov 10:00 (done)  buy milk`

  Scenario: Bin view lists the latest removal first
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the local time is now 09:00
    And the user has run `tq rm 1`
    And the local time is now 10:00
    And the user has run `tq rm 2`
    When the user runs `tq list --bin`
    Then the tasks are listed in the order "second", "first"

  Scenario: Bin view lists the highest ID first among tasks removed at once
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has added `tq add third`
    And the user has run `tq rm 1 3 2`
    When the user runs `tq list --bin`
    Then the tasks are listed in the order "third", "second", "first"

  Scenario: Empty bin
    Given the user has added `tq add buy milk`
    When the user runs `tq list --bin`
    Then the command prints `Nothing in the bin.`
    And the command exits with status 0

  Scenario: Listing while another program writes
    Given the user has added `tq add first`
    And another program holds a write lock on the task database, has written a task "second" that it has not yet saved, and keeps the lock for longer than five seconds
    When the user runs `tq list` while the lock is still held
    Then the command prints the line `#1  -  -  first` and no line with "second"
    And exits with status 0 before the lock is released

  Scenario: Listing the done view while another program writes
    Given the user has added `tq add first`
    And the user has run `tq done 1`
    And another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq list --done` while the lock is still held
    Then the command prints one task line, for task 1 "first"
    And exits with status 0 before the lock is released

  Scenario: Listing the bin view while another program writes
    Given the user has added `tq add first`
    And the user has run `tq rm 1`
    And another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq list --bin` while the lock is still held
    Then the command prints one task line, for task 1 "first"
    And exits with status 0 before the lock is released
